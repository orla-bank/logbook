from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from tools.lb.cli import main

REPO = Path(__file__).parent.parent
FIXTURE = Path(__file__).parent / "fixtures" / "board"
NOW = "NOW=2026-12-13T12:00-03:00"


def run_git(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def run_main(root: Path, *argv: str) -> tuple:
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(list(argv), root=root)
    return code, out.getvalue(), err.getvalue()


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        remote = self.tmp / "remote.git"
        run_git(self.tmp, "init", "--bare", "-q", "-b", "main", str(remote))
        self.root = self.tmp / "clone"
        run_git(self.tmp, "clone", "-q", str(remote), str(self.root))
        run_git(self.root, "checkout", "-q", "-B", "main")
        run_git(self.root, "config", "user.email", "test@example.com")
        run_git(self.root, "config", "user.name", "Test")
        shutil.copytree(FIXTURE, self.root, dirs_exist_ok=True)
        shutil.copytree(REPO / "templates", self.root / "templates")
        run_git(self.root, "add", "-A")
        run_git(self.root, "commit", "-q", "-m", "Seed the board")
        run_git(self.root, "push", "-q", "origin", "HEAD:main")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_new_keeps_literal_title(self):
        title = 'Taxa "zero": R$ 10 $(whoami) `id`'
        env = dict(os.environ, LOGBOOK_ROOT=str(self.root))
        result = subprocess.run(["make", "-s", "new", "P=keel", "T=" + title, "WHO=l-furquim", NOW],
                                cwd=REPO, env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        text = (self.root / "products" / "keel" / "cards" / "KEEL-4.md").read_text(encoding="utf-8")
        self.assertIn('title: "Taxa \\"zero\\": R$ 10 $(whoami) `id`"', text)
        self.assertEqual(run_git(self.root, "log", "-1", "--format=%s"), "Create KEEL-4")

    def test_check_exit_codes(self):
        self.assertEqual(run_main(self.root, "check", NOW)[0], 0)
        card = self.root / "products" / "keel" / "cards" / "KEEL-1.md"
        card.write_text(card.read_text(encoding="utf-8").replace("priority: ", "priority: p9 #", 1), encoding="utf-8")
        code, out, _ = run_main(self.root, "check", NOW)
        self.assertEqual(code, 1)
        self.assertIn("error", out)

    def test_check_with_bad_base_fails_cleanly(self):
        code, out, _ = run_main(self.root, "check", NOW, "BASE=does-not-exist")
        self.assertEqual(code, 1)
        self.assertIn("BASE", out)

    def test_next_json_shape(self):
        code, out, _ = run_main(self.root, "next", NOW, "WHO=l-furquim", "JSON=1")
        self.assertEqual(code, 0)
        items = json.loads(out)
        self.assertIsInstance(items, list)
        for item in items:
            self.assertEqual(set(item), {"id", "title", "product", "status", "priority", "reason"})

    def test_unknown_who_exits_2(self):
        code, _, err = run_main(self.root, "next", NOW)
        self.assertEqual(code, 2)
        self.assertIn("WHO não identificado", err)


if __name__ == "__main__":
    unittest.main()
