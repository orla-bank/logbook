from __future__ import annotations

import random
import subprocess
import time
from pathlib import Path

from .board import Board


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


def check_ready(root: Path, branch: str) -> None:
    current = run_git(root, "rev-parse", "--abbrev-ref", "HEAD")
    if current != branch:
        raise GitError("branch atual é %s; os comandos de escrita só rodam em %s" % (current, branch))
    if run_git(root, "status", "--porcelain", "--untracked-files=no"):
        raise GitError("working tree suja")
    run_git(root, "fetch", "origin")
    ahead = run_git(root, "rev-list", "origin/%s..HEAD" % branch)
    if ahead:
        raise GitError("%s tem commits que não estão em origin/%s" % (branch, branch))


def commit_change(root: Path, message: str, paths: list) -> None:
    if not paths:
        raise GitError("nada para gravar")
    names = [str(path) for path in paths]
    run_git(root, "add", "--", *names)
    run_git(root, "commit", "-q", "-m", message, "--", *names)


def run_write(root, mutate, attempts: int = 5, sleep=random_sleep, branch: str = "main") -> str:
    root = Path(root)
    check_ready(root, branch)
    for attempt in range(attempts):
        if attempt:
            sleep()
        run_git(root, "fetch", "origin")
        run_git(root, "reset", "-q", "--hard", "origin/%s" % branch)
        message, paths = mutate(Board.load(root))
        commit_change(root, message, paths)
        if call_git(root, "push", "origin", "HEAD:%s" % branch).returncode == 0:
            return run_git(root, "rev-parse", "HEAD")
    run_git(root, "reset", "-q", "--hard", "origin/%s" % branch)
    raise GitError("push recusado %d vezes" % attempts)
