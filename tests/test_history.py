from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.lb.board import Board
from tools.lb.card import Card
from tools.lb.validate import validate_against_ref, validate_change

FIXTURE = Path(__file__).parent / "fixtures" / "board"

HANDOFF_ONE = """### 2026-12-13T10:00:00-03:00 · s1 · alice
- Feito: a
- Estado: b
- Decisões: c
- Próximo passo: d
- Não fazer: e
"""

HANDOFF_TWO = HANDOFF_ONE.replace("10:00", "11:00").replace("s1", "s2")


def build_card(status="backlog", card_id="KEEL-009", product="keel", handoffs=()):
    body = "## Objetivo\n\nFazer.\n\n## Critério de aceite\n\n- [ ] Item.\n\n## Contexto\n\nNada.\n"
    if handoffs:
        body += "\n## Handoffs\n\n" + "\n".join(handoffs)
    text = "---\nid: %s\nproduct: %s\nstatus: %s\n---\n\n%s" % (card_id, product, status, body)
    return Card.parse_text(text, Path("products/%s/cards/%s.md" % (product, card_id)))


def rules(issues):
    return [issue for issue in issues if issue.level == "error"]


class ValidateChangeTest(unittest.TestCase):
    def test_rejects_edited_old_handoff(self):
        before = build_card("doing", handoffs=[HANDOFF_ONE])
        after = build_card("doing", handoffs=[HANDOFF_ONE.replace("Feito: a", "Feito: z")])
        self.assertTrue([i for i in rules(validate_change(before, after)) if i.field == "handoffs"])

    def test_rejects_reordered_handoffs(self):
        before = build_card("doing", handoffs=[HANDOFF_ONE, HANDOFF_TWO])
        after = build_card("doing", handoffs=[HANDOFF_TWO, HANDOFF_ONE])
        self.assertTrue([i for i in rules(validate_change(before, after)) if i.field == "handoffs"])

    def test_allows_appended_handoff(self):
        before = build_card("doing", handoffs=[HANDOFF_ONE])
        after = build_card("doing", handoffs=[HANDOFF_ONE, HANDOFF_TWO])
        self.assertEqual(rules(validate_change(before, after)), [])

    def test_rejects_backlog_to_done(self):
        issues = rules(validate_change(build_card("backlog"), build_card("done")))
        self.assertTrue([i for i in issues if i.field == "status"])

    def test_allows_listed_transitions(self):
        pairs = [
            ("backlog", "ready"), ("ready", "doing"), ("doing", "review"), ("review", "done"),
            ("review", "doing"), ("doing", "ready"), ("blocked", "doing"), ("doing", "blocked"),
            ("blocked", "ready"), ("ready", "blocked"), ("doing", "doing"),
        ]
        for old, new in pairs:
            self.assertEqual(rules(validate_change(build_card(old), build_card(new))), [], (old, new))

    def test_rejects_unlisted_transitions(self):
        for old, new in [("done", "doing"), ("ready", "done"), ("backlog", "doing"), ("cancelled", "ready")]:
            self.assertTrue(rules(validate_change(build_card(old), build_card(new))), (old, new))

    def test_allows_any_to_cancelled(self):
        for old in ["backlog", "ready", "doing", "review", "blocked", "done"]:
            self.assertEqual(rules(validate_change(build_card(old), build_card("cancelled"))), [], old)

    def test_rejects_deleted_card(self):
        issues = rules(validate_change(build_card("ready"), None))
        self.assertEqual(issues[0].card_id, "KEEL-009")
        self.assertEqual(issues[0].field, "file")

    def test_accepts_new_card_in_any_state(self):
        self.assertEqual(rules(validate_change(None, build_card("done"))), [])

    def test_rejects_changed_id_and_product(self):
        issues = rules(validate_change(build_card("ready"), build_card("ready", card_id="KEEL-010", product="platform")))
        self.assertEqual(sorted(i.field for i in issues), ["id", "product"])


class ValidateAgainstRefTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "repo"
        shutil.copytree(FIXTURE, self.root)
        self.git("init", "-b", "main")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "Test")
        self.commit("base")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True, text=True).stdout

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-m", message)

    def card_file(self, card_id):
        return self.root / "products" / card_id.split("-")[0].lower() / "cards" / (card_id + ".md")

    def check(self):
        return validate_against_ref(Board.load(self.root), self.root, "HEAD")

    def test_against_ref_reads_git_show(self):
        path = self.card_file("KEEL-001")
        path.write_text(path.read_text(encoding="utf-8").replace("status: backlog", "status: done"), encoding="utf-8")
        issues = rules(self.check())
        self.assertEqual([(i.card_id, i.field) for i in issues], [("KEEL-001", "status")])

    def test_against_ref_accepts_allowed_change(self):
        path = self.card_file("KEEL-001")
        path.write_text(path.read_text(encoding="utf-8").replace("status: backlog", "status: ready"), encoding="utf-8")
        self.assertEqual(rules(self.check()), [])

    def test_against_ref_rejects_deleted_card(self):
        self.card_file("KEEL-001").unlink()
        issues = rules(self.check())
        self.assertEqual([(i.card_id, i.field) for i in issues], [("KEEL-001", "file")])

    def test_against_ref_treats_rename_as_delete(self):
        self.git("mv", str(self.card_file("KEEL-001")), str(self.card_file("KEEL-001").with_name("KEEL-099.md")))
        issues = rules(self.check())
        self.assertIn(("KEEL-001", "file"), [(i.card_id, i.field) for i in issues])

    def test_against_ref_ignores_new_cards_and_other_files(self):
        self.card_file("KEEL-004").write_text(self.card_file("KEEL-001").read_text(encoding="utf-8").replace("KEEL-001", "KEEL-004"), encoding="utf-8")
        (self.root / "README.md").write_text("changed", encoding="utf-8")
        self.assertEqual(rules(self.check()), [])

    def test_against_ref_reports_unparsable_old_version(self):
        path = self.card_file("KEEL-001")
        good = path.read_text(encoding="utf-8")
        path.write_text("not a card", encoding="utf-8")
        self.commit("break")
        path.write_text(good, encoding="utf-8")
        issues = rules(validate_against_ref(Board.load(self.root), self.root, "HEAD"))
        self.assertEqual([(i.card_id, i.field) for i in issues], [("KEEL-001", "file")])
