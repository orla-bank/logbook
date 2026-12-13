from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from tools.lb.board import Board
from tools.lb.commands import CommandError, new_card, take
from tools.lb.gitops import GitError, run_write

FIXTURE = Path(__file__).parent / "fixtures" / "board"
TEMPLATES = Path(__file__).parent.parent / "templates"
NOW = datetime.fromisoformat("2026-12-13T12:00:00-03:00")


def run_git(cwd: Path, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True)
    return result.stdout.strip()


def skip_sleep() -> None:
    return None


class GitWriteTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.remote = self.tmp / "remote.git"
        run_git(self.tmp, "init", "--bare", "-q", "-b", "main", str(self.remote))
        seed = self.clone("seed")
        shutil.copytree(FIXTURE, seed, dirs_exist_ok=True)
        shutil.copytree(TEMPLATES, seed / "templates")
        run_git(seed, "add", "-A")
        run_git(seed, "commit", "-q", "-m", "Seed the board")
        run_git(seed, "push", "-q", "origin", "HEAD:main")
        self.a = self.clone("a")
        self.b = self.clone("b")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def clone(self, name: str) -> Path:
        path = self.tmp / name
        run_git(self.tmp, "clone", "-q", str(self.remote), str(path))
        run_git(path, "checkout", "-q", "-B", "main")
        run_git(path, "config", "user.email", "test@example.com")
        run_git(path, "config", "user.name", "Test")
        return path

    def create_card(self, title: str, status: str = "backlog"):
        def mutate(board: Board):
            card_id, paths = new_card(board, "keel", title, status=status, who="l-furquim", now=NOW)
            return "Create %s" % card_id, paths
        return mutate

    def read_remote_cards(self) -> list:
        listing = run_git(self.remote, "ls-tree", "--name-only", "main", "products/keel/cards/")
        return sorted(Path(line).stem for line in listing.splitlines())

    def test_writes_and_pushes_a_commit(self):
        sha = run_write(self.a, self.create_card("Journal"), sleep=skip_sleep)
        self.assertEqual(sha, run_git(self.remote, "rev-parse", "main"))
        self.assertEqual(run_git(self.remote, "log", "-1", "--format=%s", "main"), "Create KEEL-4")
        self.assertIn("KEEL-4", self.read_remote_cards())

    def test_concurrent_new_renumbers(self):
        calls = []

        def mutate_b(board: Board):
            if not calls:
                run_write(self.a, self.create_card("Do clone A"), sleep=skip_sleep)
            calls.append(1)
            return self.create_card("Do clone B")(board)

        run_write(self.b, mutate_b, sleep=skip_sleep)
        self.assertEqual(len(calls), 2)
        self.assertEqual(self.read_remote_cards(), ["KEEL-1", "KEEL-2", "KEEL-3", "KEEL-4", "KEEL-5"])
        log = run_git(self.remote, "log", "--format=%s", "-2", "main").splitlines()
        self.assertEqual(log, ["Create KEEL-5", "Create KEEL-4"])
        text = run_git(self.remote, "show", "main:products/keel/cards/KEEL-5.md")
        self.assertIn("Do clone B", text)

    def test_concurrent_take_second_fails_with_owner(self):
        run_write(self.a, self.create_card("Estorno", status="ready"), sleep=skip_sleep)
        calls = []

        def take_by(who: str, session: str):
            def mutate(board: Board):
                return "Take KEEL-4", take(board, "KEEL-4", who, session, now=NOW)
            return mutate

        def mutate_b(board: Board):
            if not calls:
                run_write(self.a, take_by("orchestrator", "s-a"), sleep=skip_sleep)
            calls.append(1)
            return take_by("l-furquim", "s-b")(board)

        with self.assertRaises(CommandError) as raised:
            run_write(self.b, mutate_b, sleep=skip_sleep)
        self.assertIn("orchestrator", str(raised.exception))
        self.assertEqual(len(calls), 2)
        text = run_git(self.remote, "show", "main:products/keel/cards/KEEL-4.md")
        self.assertIn("by: orchestrator", text)
        self.assertNotIn("by: l-furquim", text)

    def test_refuses_dirty_tree(self):
        card = self.a / "products" / "keel" / "cards" / "KEEL-1.md"
        card.write_text(card.read_text(encoding="utf-8") + "\nsujo\n", encoding="utf-8")
        with self.assertRaises(GitError) as raised:
            run_write(self.a, self.create_card("Journal"), sleep=skip_sleep)
        self.assertIn("working tree suja", str(raised.exception))
        self.assertIn("sujo", card.read_text(encoding="utf-8"))

    def test_ignores_untracked_files(self):
        (self.a / "notes.txt").write_text("rascunho\n", encoding="utf-8")
        run_write(self.a, self.create_card("Journal"), sleep=skip_sleep)
        self.assertTrue((self.a / "notes.txt").exists())
        self.assertIn("KEEL-4", self.read_remote_cards())

    def test_refuses_other_branch(self):
        run_git(self.a, "checkout", "-q", "-b", "feature")
        with self.assertRaises(GitError) as raised:
            run_write(self.a, self.create_card("Journal"), sleep=skip_sleep)
        self.assertIn("feature", str(raised.exception))
        self.assertEqual(self.read_remote_cards(), ["KEEL-1", "KEEL-2", "KEEL-3"])

    def test_refuses_unpushed_commits(self):
        (self.a / "extra.txt").write_text("local\n", encoding="utf-8")
        run_git(self.a, "add", "extra.txt")
        run_git(self.a, "commit", "-q", "-m", "Add a local commit")
        local = run_git(self.a, "rev-parse", "HEAD")
        with self.assertRaises(GitError):
            run_write(self.a, self.create_card("Journal"), sleep=skip_sleep)
        self.assertEqual(run_git(self.a, "rev-parse", "HEAD"), local)

    def test_refuses_empty_change(self):
        with self.assertRaises(GitError) as raised:
            run_write(self.a, lambda board: ("Nothing", []), sleep=skip_sleep)
        self.assertIn("nada para gravar", str(raised.exception))

    def test_command_error_is_not_retried(self):
        calls = []

        def mutate(board: Board):
            calls.append(1)
            raise CommandError("card KEEL-9 não existe")

        with self.assertRaises(CommandError):
            run_write(self.a, mutate, sleep=skip_sleep)
        self.assertEqual(len(calls), 1)

    def test_reports_fetch_failure(self):
        run_git(self.a, "remote", "set-url", "origin", str(self.tmp / "missing.git"))
        with self.assertRaises(GitError):
            run_write(self.a, self.create_card("Journal"), sleep=skip_sleep)

    def test_refuses_to_overwrite_untracked_file(self):
        run_write(self.b, self.create_card("Journal"), sleep=skip_sleep)
        draft = self.a / "products" / "keel" / "cards" / "KEEL-4.md"
        draft.write_text("rascunho\n", encoding="utf-8")
        with self.assertRaises(GitError) as raised:
            run_write(self.a, self.create_card("Outro"), sleep=skip_sleep)
        self.assertIn("products/keel/cards/KEEL-4.md", str(raised.exception))
        self.assertEqual(draft.read_text(encoding="utf-8"), "rascunho\n")

    def test_push_failure_is_not_retried(self):
        run_git(self.a, "remote", "set-url", "--push", "origin", str(self.tmp / "missing.git"))
        calls = []

        def mutate(board: Board):
            calls.append(1)
            return self.create_card("Journal")(board)

        with self.assertRaises(GitError) as raised:
            run_write(self.a, mutate, sleep=skip_sleep)
        self.assertEqual(len(calls), 1)
        self.assertIn("missing.git", str(raised.exception))
        self.assertEqual(run_git(self.a, "rev-parse", "HEAD"), run_git(self.a, "rev-parse", "origin/main"))

    def test_keeps_tracked_edit_made_during_retry(self):
        hook = self.remote / "hooks" / "pre-receive"
        hook.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        hook.chmod(0o755)
        card = self.a / "products" / "keel" / "cards" / "KEEL-1.md"

        def edit_tracked():
            card.write_text(card.read_text(encoding="utf-8") + "\neditado\n", encoding="utf-8")

        with self.assertRaises(GitError) as raised:
            run_write(self.a, self.create_card("Journal"), sleep=edit_tracked)
        self.assertIn("working tree suja", str(raised.exception))
        self.assertIn("editado", card.read_text(encoding="utf-8"))

    def test_restores_paths_when_commit_fails(self):
        hook = self.a / ".git" / "hooks" / "pre-commit"
        hook.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        hook.chmod(0o755)
        with self.assertRaises(GitError):
            run_write(self.a, self.create_card("Journal"), sleep=skip_sleep)
        self.assertFalse((self.a / "products" / "keel" / "cards" / "KEEL-4.md").exists())
        self.assertEqual(run_git(self.a, "status", "--porcelain"), "")

    def test_gives_up_after_attempts(self):
        hook = self.remote / "hooks" / "pre-receive"
        hook.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        hook.chmod(0o755)
        sleeps = []
        calls = []

        def mutate(board: Board):
            calls.append(1)
            return self.create_card("Journal")(board)

        with self.assertRaises(GitError) as raised:
            run_write(self.a, mutate, sleep=lambda: sleeps.append(1))
        self.assertIn("5", str(raised.exception))
        self.assertIn("pre-receive", str(raised.exception))
        self.assertEqual(len(calls), 5)
        self.assertEqual(len(sleeps), 4)
        self.assertEqual(run_git(self.a, "rev-parse", "HEAD"), run_git(self.a, "rev-parse", "origin/main"))
        self.assertEqual(self.read_remote_cards(), ["KEEL-1", "KEEL-2", "KEEL-3"])


if __name__ == "__main__":
    unittest.main()
