from __future__ import annotations

import shutil
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from tools.lb.board import Board
from tools.lb.card import Card
from tools.lb.commands import (
    CommandError, brief, handoff, move, new_card, next_cards, release, take,
)

FIXTURE = Path(__file__).parent / "fixtures" / "board"
TEMPLATES = Path(__file__).parent.parent / "templates"
NOW = datetime.fromisoformat("2026-12-13T12:00:00-03:00")

HANDOFF_BODY = """- Feito: repositório do journal.
- Estado: testes passando.
- Decisões: nenhuma nova.
- Próximo passo: estorno.
- Não fazer: não mexer no saldo."""

CARD_TEXT = """---
id: {id}
title: "{title}"
product: keel
type: feature
status: {status}
priority: {priority}
size: m
tags: [{tags}]
repos: [keel-ledger]
modules: [ledger]
legacy: []
epic: ""
depends_on: [{depends}]
owner: ""
{claims}blocked_by: ""
reason: ""
evidence: []
created: "{created}"
updated: "{created}"
---

## Objetivo

Algo.

## Critério de aceite

- [ ] Feito.

## Contexto

Nada.
"""


class CommandsTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "board"
        shutil.copytree(FIXTURE, self.root)
        shutil.copytree(TEMPLATES, self.root / "templates")

    def card_file(self, card_id):
        product = card_id.split("-")[0].lower()
        return self.root / "products" / product / "cards" / (card_id + ".md")

    def write_card(self, card_id, status="ready", priority="p2", created="2026-12-13T10:00:00-03:00",
                   tags="", depends="", claim_by=None, claim_until=None):
        claims = ""
        if claim_by:
            claims = 'claims:\n  - by: %s\n    session: s1\n    front: ""\n    until: "%s"\n' % (claim_by, claim_until)
        text = CARD_TEXT.format(
            id=card_id, title="Card " + card_id, status=status, priority=priority,
            tags=tags, depends=depends, claims=claims, created=created,
        )
        self.card_file(card_id).write_text(text, encoding="utf-8")

    def load(self):
        return Board.load(self.root)

    def reload_card(self, card_id):
        return Card.read_file(self.card_file(card_id))


class NewCardTest(CommandsTestCase):
    def test_new_uses_next_number(self):
        board = self.load()
        card_id, paths = new_card(board, "keel", 'Título: com "aspas" e #', who="l-furquim", now=NOW)
        self.assertEqual(card_id, "KEEL-4")
        self.assertEqual(paths, [self.card_file("KEEL-4")])
        card = self.reload_card("KEEL-4")
        self.assertEqual(card.meta["title"], 'Título: com "aspas" e #')
        self.assertEqual(card.meta["status"], "backlog")
        self.assertEqual(card.meta["owner"], "l-furquim")
        self.assertEqual(card.meta["created"], "2026-12-13")
        self.assertEqual(card.meta["updated"], "2026-12-13T12:00-03:00")
        self.assertIsNotNone(card.section("Objetivo"))
        self.assertNotIn(b"\r\n", self.card_file("KEEL-4").read_bytes())
        second, _ = new_card(board, "keel", "Outro", who="l-furquim", now=NOW)
        self.assertEqual(second, "KEEL-5")

    def test_new_refuses_unknown_person_and_naive_now(self):
        board = self.load()
        with self.assertRaises(CommandError):
            new_card(board, "keel", "X", who="ghost", now=NOW)
        with self.assertRaises(CommandError):
            new_card(board, "keel", "X", who="l-furquim", now=datetime(2026, 12, 13, 12))
        with self.assertRaises(CommandError):
            take(board, "PLATFORM-1", "l-furquim", "s9")
        self.assertFalse(self.card_file("KEEL-4").exists())


class TakeTest(CommandsTestCase):
    def test_take_moves_ready_to_doing(self):
        board = self.load()
        paths = take(board, "PLATFORM-1", "l-furquim", "s9", now=NOW)
        self.assertEqual(paths, [self.card_file("PLATFORM-1")])
        card = self.reload_card("PLATFORM-1")
        self.assertEqual(card.meta["status"], "doing")
        self.assertEqual(card.meta["claims"], [
            {"by": "l-furquim", "session": "s9", "front": "", "until": "2026-12-13T16:00-03:00"},
        ])

    def test_take_refuses_live_claim_of_other(self):
        board = self.load()
        with self.assertRaises(CommandError) as raised:
            take(board, "KEEL-2", "l-furquim", "s9", front="F1", now=NOW)
        self.assertEqual(str(raised.exception), "KEEL-2 já pego por orchestrator até 2026-12-13T16:00:00-03:00")
        self.assertEqual(len(self.reload_card("KEEL-2").meta["claims"]), 1)

    def test_take_other_free_front(self):
        board = self.load()
        take(board, "KEEL-2", "l-furquim", "s9", front="F2", now=NOW)
        claims = self.reload_card("KEEL-2").meta["claims"]
        self.assertEqual([(c["by"], c["front"]) for c in claims], [("orchestrator", "F1"), ("l-furquim", "F2")])

    def test_take_replaces_expired_claims(self):
        board = self.load()
        later = NOW + timedelta(hours=5)
        take(board, "KEEL-2", "l-furquim", "s9", front="F1", now=later)
        claims = self.reload_card("KEEL-2").meta["claims"]
        self.assertEqual(claims, [
            {"by": "l-furquim", "session": "s9", "front": "F1", "until": "2026-12-13T21:00-03:00"},
        ])

    def test_take_card_conflicts_with_front_claim(self):
        board = self.load()
        with self.assertRaises(CommandError) as raised:
            take(board, "KEEL-2", "l-furquim", "s9", now=NOW)
        self.assertIn("já pego por orchestrator", str(raised.exception))

    def test_take_replaces_own_claim_of_other_kind(self):
        board = self.load()
        take(board, "KEEL-2", "orchestrator", "local_ab12", now=NOW)
        claims = self.reload_card("KEEL-2").meta["claims"]
        self.assertEqual([(c["by"], c["front"]) for c in claims], [("orchestrator", "")])
        take(board, "KEEL-2", "orchestrator", "local_ab12", front="F2", now=NOW)
        claims = self.reload_card("KEEL-2").meta["claims"]
        self.assertEqual([(c["by"], c["front"]) for c in claims], [("orchestrator", "F2")])

    def test_write_ignores_errors_on_other_cards(self):
        self.write_card("KEEL-4", status="ready")
        path = self.card_file("KEEL-4")
        path.write_text(path.read_text(encoding="utf-8").replace("priority: p2", "priority: p9"), encoding="utf-8")
        (self.root / "products" / "keel" / "cards" / "KEEL-5.md").write_text("sem frontmatter\n", encoding="utf-8")
        board = self.load()
        take(board, "PLATFORM-1", "l-furquim", "s9", now=NOW)
        move(board, "PLATFORM-1", "ready", "l-furquim", now=NOW)
        self.assertEqual(self.reload_card("PLATFORM-1").meta["status"], "ready")
        with self.assertRaises(CommandError):
            move(board, "KEEL-4", "doing", "l-furquim", now=NOW)

    def test_take_refuses_unknown_front_and_backlog(self):
        board = self.load()
        with self.assertRaises(CommandError):
            take(board, "KEEL-2", "l-furquim", "s9", front="F9", now=NOW)
        with self.assertRaises(CommandError):
            take(board, "KEEL-1", "l-furquim", "s9", now=NOW)


class ReleaseTest(CommandsTestCase):
    def test_release_last_claim_goes_back_to_ready(self):
        board = self.load()
        release(board, "KEEL-2", "orchestrator", front="F1", now=NOW)
        card = self.reload_card("KEEL-2")
        self.assertNotIn("claims", card.meta)
        self.assertEqual(card.meta["status"], "ready")
        self.assertEqual(card.meta["updated"], "2026-12-13T12:00-03:00")

    def test_release_without_claim_fails(self):
        board = self.load()
        with self.assertRaises(CommandError):
            release(board, "KEEL-2", "l-furquim", front="F1", now=NOW)


class MoveTest(CommandsTestCase):
    def tick_criteria(self, card_id):
        path = self.card_file(card_id)
        path.write_text(path.read_text(encoding="utf-8").replace("- [ ]", "- [x]"), encoding="utf-8")

    def test_move_done_drops_claims(self):
        self.tick_criteria("KEEL-2")
        board = self.load()
        url = "https://github.com/orla-bank/keel-ledger/pull/7"
        move(board, "KEEL-2", "review", "orchestrator", now=NOW, evidence=url)
        move(board, "KEEL-2", "done", "orchestrator", now=NOW, evidence=url)
        card = self.reload_card("KEEL-2")
        self.assertEqual(card.meta["status"], "done")
        self.assertNotIn("claims", card.meta)
        self.assertEqual(card.meta["evidence"], [url])

    def test_move_done_refuses_unchecked_criteria(self):
        board = self.load()
        url = "https://github.com/orla-bank/keel-ledger/pull/7"
        move(board, "KEEL-2", "review", "orchestrator", now=NOW, evidence=url)
        before = self.card_file("KEEL-2").read_text(encoding="utf-8")
        with self.assertRaises(CommandError) as raised:
            move(board, "KEEL-2", "done", "orchestrator", now=NOW)
        self.assertIn("unchecked criteria", str(raised.exception))
        self.assertEqual(self.card_file("KEEL-2").read_text(encoding="utf-8"), before)
        self.assertEqual(board.cards["KEEL-2"].meta["status"], "review")

    def test_move_refuses_forbidden_transition(self):
        board = self.load()
        with self.assertRaises(CommandError) as raised:
            move(board, "KEEL-1", "doing", "l-furquim", now=NOW)
        self.assertIn("cannot go from backlog to doing", str(raised.exception))

    def test_move_blocked_and_cancelled_set_fields(self):
        board = self.load()
        move(board, "PLATFORM-1", "blocked", "l-furquim", now=NOW, blocked_by="KEEL-2")
        self.assertEqual(self.reload_card("PLATFORM-1").meta["blocked_by"], "KEEL-2")
        move(board, "KEEL-2", "cancelled", "l-furquim", now=NOW, reason="fora do escopo")
        card = self.reload_card("KEEL-2")
        self.assertEqual(card.meta["reason"], "fora do escopo")
        self.assertNotIn("claims", card.meta)


class HandoffTest(CommandsTestCase):
    def test_handoff_requires_five_fields(self):
        board = self.load()
        before = self.card_file("KEEL-2").read_text(encoding="utf-8")
        body = "\n".join(line for line in HANDOFF_BODY.split("\n") if not line.startswith("- Não fazer"))
        with self.assertRaises(CommandError) as raised:
            handoff(board, "KEEL-2", "orchestrator", "local_ab12", body, now=NOW)
        self.assertIn("Não fazer", str(raised.exception))
        self.assertEqual(self.card_file("KEEL-2").read_text(encoding="utf-8"), before)

    def test_handoff_renews_claim(self):
        board = self.load()
        later = NOW + timedelta(hours=1)
        handoff(board, "KEEL-2", "orchestrator", "local_ab12", HANDOFF_BODY, now=later)
        card = self.reload_card("KEEL-2")
        last = card.handoffs()[-1]
        self.assertEqual(last.raw.split("\n")[0], "### 2026-12-13T13:00-03:00 · local_ab12 · orchestrator · F1")
        self.assertEqual(last.fields["Próximo passo"], "estorno.")
        self.assertEqual(len(card.handoffs()), 2)
        self.assertEqual(card.meta["claims"][0]["until"], "2026-12-13T17:00-03:00")

    def test_handoff_without_claim_has_no_front(self):
        board = self.load()
        handoff(board, "KEEL-2", "l-furquim", "s9", HANDOFF_BODY, now=NOW)
        card = self.reload_card("KEEL-2")
        self.assertEqual(card.handoffs()[-1].front, None)
        self.assertEqual(card.meta["claims"][0]["until"], "2026-12-13T16:00:00-03:00")


class NextTest(CommandsTestCase):
    def test_next_order(self):
        self.write_card("KEEL-4", status="doing", claim_by="l-furquim", claim_until="2026-12-13T11:00:00-03:00")
        self.write_card("KEEL-5", priority="p1", created="2026-12-13T11:30:00-03:00")
        self.write_card("KEEL-6", priority="p2", created="2026-12-13T08:00:00-03:00")
        self.write_card("KEEL-7", priority="", created="2026-12-13T11:00:00-03:00")
        board = self.load()
        result = next_cards(board, "orchestrator", NOW)
        self.assertEqual(
            [item["id"] for item in result],
            ["KEEL-2", "KEEL-4", "KEEL-5", "KEEL-6", "PLATFORM-1", "KEEL-7"],
        )
        self.assertEqual(result[0]["reason"], "seu claim até 16:00")
        self.assertEqual(result[1]["reason"], "claim vencido")
        self.assertEqual(result[2]["reason"], "pronto, p1")
        self.assertEqual(set(result[0]), {"id", "title", "product", "status", "priority", "reason"})

    def test_next_filters_and_limit(self):
        self.write_card("KEEL-5", priority="p1")
        board = self.load()
        self.assertEqual([i["id"] for i in next_cards(board, "orchestrator", NOW, product="platform")], ["PLATFORM-1"])
        self.assertEqual([i["id"] for i in next_cards(board, "orchestrator", NOW, tag="security")], ["PLATFORM-1"])
        self.assertEqual(len(next_cards(board, "orchestrator", NOW, limit=2)), 2)

    def test_next_skips_needs_decision_and_open_deps(self):
        self.write_card("KEEL-8", tags="needs-decision")
        self.write_card("KEEL-9", depends="KEEL-1")
        self.write_card("KEEL-10", depends="KEEL-3")
        board = self.load()
        ids = [item["id"] for item in next_cards(board, "l-furquim", NOW)]
        self.assertIn("KEEL-10", ids)
        self.assertNotIn("KEEL-8", ids)
        self.assertNotIn("KEEL-9", ids)
        self.assertNotIn("KEEL-2", ids)


class SessionClaimTest(CommandsTestCase):
    def test_same_login_other_session_cannot_take_live_front(self):
        board = self.load()
        take(board, "KEEL-2", "l-furquim", "sA", front="F2", now=NOW)
        with self.assertRaises(CommandError):
            take(board, "KEEL-2", "l-furquim", "sC", front="F2", now=NOW)

    def test_handoff_uses_front_of_own_session(self):
        board = self.load()
        take(board, "KEEL-2", "l-furquim", "sB", front="F2", now=NOW)
        handoff(board, "KEEL-2", "l-furquim", "sB", HANDOFF_BODY, now=NOW)
        last = board.cards["KEEL-2"].handoffs()[-1]
        self.assertEqual((last.session, last.front), ("sB", "F2"))


class BriefTest(CommandsTestCase):
    def test_brief_keeps_last_handoff_per_front(self):
        (self.root / "products" / "keel" / "BRIEF.md").write_text("# Keel\n", encoding="utf-8")
        board = self.load()
        handoff(board, "KEEL-2", "orchestrator", "local_ab12", HANDOFF_BODY.replace("estorno.", "F1 de novo."), now=NOW)
        handoff(board, "KEEL-2", "l-furquim", "s9", HANDOFF_BODY.replace("estorno.", "geral."), now=NOW)
        take(board, "KEEL-2", "l-furquim", "s9", front="F2", now=NOW)
        handoff(board, "KEEL-2", "l-furquim", "s9", HANDOFF_BODY.replace("estorno.", "F2."), now=NOW)
        result = brief(board, "KEEL-2")
        self.assertEqual(result["brief"], "# Keel\n")
        self.assertNotIn("## Handoffs", result["card"])
        self.assertIn("## Frentes", result["card"])
        self.assertEqual(len(result["handoffs"]), 3)
        joined = "\n".join(result["handoffs"])
        self.assertIn("F1 de novo.", joined)
        self.assertIn("geral.", joined)
        self.assertIn("F2.", joined)
        self.assertNotIn("escrever o repositório", joined)
        only = brief(board, "KEEL-2", front="F2")
        self.assertEqual(len(only["handoffs"]), 1)
        self.assertIn("F2.", only["handoffs"][0])


    def test_brief_sorts_naive_handoff_timestamps(self):
        path = self.card_file("KEEL-2")
        path.write_text(path.read_text(encoding="utf-8").replace(
            "### 2026-12-13T11:00:00-03:00", "### 2026-12-13T11:00:00"), encoding="utf-8")
        board = self.load()
        handoff(board, "KEEL-2", "l-furquim", "s9", HANDOFF_BODY, now=NOW)
        result = brief(board, "KEEL-2")
        self.assertEqual(len(result["handoffs"]), 2)
        self.assertTrue(result["handoffs"][0].startswith("### 2026-12-13T11:00:00 "))

if __name__ == "__main__":
    unittest.main()
