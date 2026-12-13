from __future__ import annotations

import random
import subprocess
import time
from pathlib import Path

from .board import Board

REJECTION_MARKERS = ("[rejected]", "[remote rejected]")


class GitError(RuntimeError):
    pass


def random_sleep() -> None:
    time.sleep(random.uniform(0.2, 1.5))


def call_git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)


def run_git(root: Path, *args: str) -> str:
    result = call_git(root, *args)
    if result.returncode != 0:
        raise GitError("git %s falhou: %s" % (" ".join(args), result.stderr.strip()))
    return result.stdout.strip()


def check_clean(root: Path) -> None:
    if run_git(root, "status", "--porcelain", "--untracked-files=no"):
        raise GitError("working tree suja")


def check_ready(root: Path, branch: str) -> None:
    current = run_git(root, "rev-parse", "--abbrev-ref", "HEAD")
    if current != branch:
        raise GitError("branch atual é %s; os comandos de escrita só rodam em %s" % (current, branch))
    check_clean(root)
    run_git(root, "fetch", "origin")
    ahead = run_git(root, "rev-list", "origin/%s..HEAD" % branch)
    if ahead:
        raise GitError("%s tem commits que não estão em origin/%s" % (branch, branch))


def reset_to_remote(root: Path, branch: str) -> None:
    check_clean(root)
    untracked = set(run_git(root, "ls-files", "--others").splitlines())
    remote = set(run_git(root, "ls-tree", "-r", "--name-only", "origin/%s" % branch).splitlines())
    clobbered = sorted(untracked & remote)
    if clobbered:
        raise GitError("arquivos não rastreados seriam sobrescritos: %s" % ", ".join(clobbered))
    run_git(root, "reset", "-q", "--hard", "origin/%s" % branch)


def to_relative(root: Path, path) -> str:
    path = Path(path)
    if path.is_absolute():
        return str(path.resolve().relative_to(root.resolve()))
    return str(path)


def restore_paths(root: Path, names: list) -> None:
    call_git(root, "reset", "-q", "--", *names)
    for name in names:
        if call_git(root, "cat-file", "-e", "HEAD:%s" % name).returncode == 0:
            call_git(root, "checkout", "-q", "HEAD", "--", name)
        else:
            (root / name).unlink(missing_ok=True)


def commit_change(root: Path, message: str, paths: list) -> None:
    if not paths:
        raise GitError("nada para gravar")
    names = [to_relative(root, path) for path in paths]
    try:
        run_git(root, "add", "--", *names)
        run_git(root, "commit", "-q", "-m", message, "--", *names)
    except GitError:
        restore_paths(root, names)
        raise


def drop_commit(root: Path, branch: str, reason: str) -> GitError:
    try:
        reset_to_remote(root, branch)
    except GitError as error:
        return GitError("%s; %s" % (reason, error))
    return GitError(reason)


def run_write(root, mutate, attempts: int = 5, sleep=random_sleep, branch: str = "main") -> str:
    root = Path(root)
    check_ready(root, branch)
    stderr = ""
    for attempt in range(attempts):
        if attempt:
            sleep()
        run_git(root, "fetch", "origin")
        reset_to_remote(root, branch)
        message, paths = mutate(Board.load(root))
        commit_change(root, message, paths)
        push = call_git(root, "push", "origin", "HEAD:%s" % branch)
        if push.returncode == 0:
            return run_git(root, "rev-parse", "HEAD")
        stderr = push.stderr.strip()
        if not any(marker in stderr for marker in REJECTION_MARKERS):
            raise drop_commit(root, branch, "git push falhou: %s" % stderr)
    raise drop_commit(root, branch, "push recusado %d vezes: %s" % (attempts, stderr))
