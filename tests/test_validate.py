from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from tools.lb.board import Board
from tools.lb.card import Card
from tools.lb.validate import Issue, claim_alive, validate_board

FIXTURE = Path(__file__).parent / "fixtures" / "board"
NOW = datetime.fromisoformat("2026-12-13T12:00:00-03:00")


class BoardTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "board"
        shutil.copytree(FIXTURE, self.root)

    def card_file(self, card_id):
        product = card_id.split("-")[0].lower()
        return self.root / "products" / product / "cards" / (card_id + ".md")

    def patch(self, card_id, old, new, count=1):
        path = self.card_file(card_id)
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, count), encoding="utf-8")

    def issues(self):
        return validate_board(Board.load(self.root), NOW)

    def find(self, card_id, field, level="error"):
        return [
            issue for issue in self.issues()
            if issue.card_id == card_id and issue.field == field and issue.level == level
        ]

    def assertRejects(self, card_id, field):
        self.assertTrue(self.find(card_id, field), "expected an error on %s.%s" % (card_id, field))


class BoardLoadTest(BoardTestCase):
    def test_loads_products_people_and_cards(self):
        board = Board.load(self.root)
        self.assertEqual(sorted(board.products), ["keel", "platform"])
        self.assertEqual(board.products["keel"].prefix, "KEEL")
        self.assertEqual(board.products["platform"].repos, ["platform-iam", "platform-catalog"])
        self.assertEqual(board.people["orchestrator"].kind, "agent")
        self.assertEqual(sorted(board.cards), ["KEEL-001", "KEEL-002", "KEEL-003", "PLATFORM-001"])

    def test_resolves_card_path_and_next_number(self):
        board = Board.load(self.root)
        self.assertEqual(board.card_path("keel", "KEEL-004"), self.root / "products" / "keel" / "cards" / "KEEL-004.md")
        self.assertEqual(board.next_number("keel"), 4)
        self.assertEqual(board.next_number("platform"), 2)

    def test_next_number_starts_at_one_for_an_empty_product(self):
        shutil.rmtree(self.root / "products" / "platform" / "cards")
        (self.root / "products" / "platform" / "cards").mkdir()
        self.assertEqual(Board.load(self.root).next_number("platform"), 1)

    def test_unparseable_card_becomes_an_error_issue(self):
        self.card_file("KEEL-003").write_text("no frontmatter here\n", encoding="utf-8")
        board = Board.load(self.root)
        self.assertNotIn("KEEL-003", board.cards)
        found = [issue for issue in validate_board(board, NOW) if issue.card_id == "KEEL-003"]
        self.assertEqual([(i.level, i.field) for i in found], [("error", "file")])


class StaticValidationTest(BoardTestCase):
    def test_fixture_board_is_clean(self):
        self.assertEqual(self.issues(), [])

    def test_rejects_id_that_differs_from_filename(self):
        self.patch("KEEL-003", "id: KEEL-003", "id: KEEL-009")
        self.assertRejects("KEEL-009", "id")

    def test_rejects_id_with_foreign_prefix(self):
        self.patch("KEEL-003", "id: KEEL-003", "id: PLATFORM-003")
        self.assertRejects("PLATFORM-003", "id")

    def test_rejects_product_that_differs_from_folder(self):
        self.patch("KEEL-003", "product: keel", "product: platform")
        self.assertRejects("KEEL-003", "product")

    def test_rejects_invalid_type(self):
        self.patch("PLATFORM-001", "type: feature", "type: story")
        self.assertRejects("PLATFORM-001", "type")

    def test_rejects_invalid_status(self):
        self.patch("PLATFORM-001", "status: ready", "status: wip")
        self.assertRejects("PLATFORM-001", "status")

    def test_rejects_invalid_priority(self):
        self.patch("PLATFORM-001", "priority: p2", "priority: p9")
        self.assertRejects("PLATFORM-001", "priority")

    def test_accepts_empty_priority(self):
        self.patch("PLATFORM-001", "priority: p2", 'priority: ""')
        self.assertEqual(self.issues(), [])

    def test_rejects_invalid_size(self):
        self.patch("PLATFORM-001", "size: m", "size: xl")
        self.assertRejects("PLATFORM-001", "size")

    def test_rejects_unknown_tag(self):
        self.patch("PLATFORM-001", "tags: [security]", "tags: [shiny]")
        self.assertRejects("PLATFORM-001", "tags")

    def test_rejects_repo_of_another_product(self):
        self.patch("PLATFORM-001", "repos: [platform-iam, apis]", "repos: [keel-ledger]")
        self.assertRejects("PLATFORM-001", "repos")

    def test_accepts_shared_repo(self):
        self.patch("PLATFORM-001", "repos: [platform-iam, apis]", "repos: [platform-iam, edge, e2e]")
        self.assertEqual(self.issues(), [])

    def test_ocean_accepts_any_product_repo(self):
        products = json.loads((self.root / "products.yml").read_text(encoding="utf-8"))
        products["products"].append(
            {"slug": "ocean", "prefix": "OCEAN", "title": "Orla Ocean", "modules": [], "repos": ["payments"]}
        )
        (self.root / "products.yml").write_text(json.dumps(products), encoding="utf-8")
        cards = self.root / "products" / "ocean" / "cards"
        cards.mkdir(parents=True)
        text = self.card_file("PLATFORM-001").read_text(encoding="utf-8")
        text = text.replace("PLATFORM-001", "OCEAN-001").replace("product: platform", "product: ocean")
        text = text.replace("repos: [platform-iam, apis]", "repos: [keel-ledger, payments, apis]")
        text = text.replace("modules: [iam]", "modules: []")
        (cards / "OCEAN-001.md").write_text(text, encoding="utf-8")
        self.assertEqual(self.issues(), [])

    def test_rejects_module_of_another_product(self):
        self.patch("PLATFORM-001", "modules: [iam]", "modules: [ledger]")
        self.assertRejects("PLATFORM-001", "modules")

    def test_rejects_epic_that_does_not_exist(self):
        self.patch("KEEL-002", "epic: KEEL-001", "epic: KEEL-099")
        self.assertRejects("KEEL-002", "epic")

    def test_rejects_epic_that_is_not_an_epic_card(self):
        self.patch("KEEL-002", "epic: KEEL-001", "epic: KEEL-003")
        self.assertRejects("KEEL-002", "epic")

    def test_rejects_epic_that_has_an_epic(self):
        self.patch("KEEL-001", 'epic: ""', "epic: KEEL-001")
        self.assertRejects("KEEL-001", "epic")

    def test_rejects_depends_on_missing_card(self):
        self.patch("KEEL-002", "depends_on: [KEEL-003]", "depends_on: [KEEL-099]")
        self.assertRejects("KEEL-002", "depends_on")

    def test_rejects_ready_without_acceptance_criteria(self):
        self.patch("PLATFORM-001", "- [ ] Escopos publicados no catálogo.", "")
        self.assertRejects("PLATFORM-001", "acceptance")

    def test_rejects_doing_without_claim(self):
        self.patch("PLATFORM-001", "status: ready", "status: doing")
        self.assertRejects("PLATFORM-001", "claims")

    def test_rejects_review_without_evidence(self):
        self.patch("PLATFORM-001", "status: ready", "status: review")
        self.assertRejects("PLATFORM-001", "evidence")

    def test_rejects_blocked_without_blocked_by(self):
        self.patch("PLATFORM-001", "status: ready", "status: blocked")
        self.assertRejects("PLATFORM-001", "blocked_by")

    def test_rejects_done_without_evidence(self):
        self.patch("KEEL-003", 'evidence: [https://github.com/orla-bank/keel-accounts/pull/1]', "evidence: []")
        self.assertRejects("KEEL-003", "evidence")

    def test_rejects_done_with_unchecked_criterion(self):
        self.patch("KEEL-003", "- [x] Modelo documentado.", "- [ ] Modelo documentado.")
        self.assertRejects("KEEL-003", "acceptance")

    def test_rejects_done_with_claims(self):
        self.patch(
            "KEEL-003",
            "blocked_by:",
            'claims:\n  - by: orchestrator\n    session: s1\n    front: ""\n    until: "2026-12-13T16:00:00-03:00"\nblocked_by:',
        )
        self.assertRejects("KEEL-003", "claims")

    def test_rejects_cancelled_without_reason(self):
        self.patch("PLATFORM-001", "status: ready", "status: cancelled")
        self.assertRejects("PLATFORM-001", "reason")

    def test_rejects_cancelled_with_claims(self):
        self.patch("KEEL-002", "status: doing", "status: cancelled")
        self.patch("KEEL-002", 'reason: ""', "reason: descartado")
        self.assertRejects("KEEL-002", "claims")

    def test_rejects_large_card_without_fronts(self):
        self.patch("PLATFORM-001", "size: m", "size: l")
        self.assertRejects("PLATFORM-001", "frentes")

    def test_rejects_more_than_seven_criteria_on_a_small_card(self):
        extra = "".join("- [ ] Critério %d.\n" % n for n in range(8))
        self.patch("PLATFORM-001", "- [ ] Escopos publicados no catálogo.\n", extra)
        self.assertRejects("PLATFORM-001", "acceptance")

    def test_accepts_more_than_seven_criteria_on_a_large_card(self):
        extra = "".join("- [ ] Critério %d.\n" % n for n in range(8))
        self.patch("KEEL-002", "- [ ] Journal postado.\n", extra)
        self.assertEqual(self.issues(), [])

    def test_rejects_overlapping_fronts_without_dependency(self):
        self.patch("KEEL-002", "- depende de: F1", "- depende de: —")
        self.patch("KEEL-002", "- arquivos: src/main/reverse", "- arquivos: src/main/post/sub")
        self.assertRejects("KEEL-002", "frentes")

    def test_accepts_overlapping_fronts_with_dependency(self):
        self.patch("KEEL-002", "- arquivos: src/main/reverse", "- arquivos: src/main/post/sub")
        self.assertEqual(self.issues(), [])

    def test_does_not_treat_similar_names_as_overlap(self):
        self.patch("KEEL-002", "- depende de: F1", "- depende de: —")
        self.patch("KEEL-002", "- arquivos: src/main/reverse", "- arquivos: src/main/poster")
        self.assertEqual(self.issues(), [])

    def test_rejects_duplicate_front_ids(self):
        self.patch("KEEL-002", "### F2 · Estornar", "### F1 · Estornar")
        self.assertRejects("KEEL-002", "frentes")

    def test_rejects_front_depending_on_unknown_front(self):
        self.patch("KEEL-002", "- depende de: F1", "- depende de: F9")
        self.assertRejects("KEEL-002", "frentes")

    def test_rejects_handoff_missing_a_field(self):
        self.patch("KEEL-002", "- Não fazer: não criar saldo na tabela.", "")
        self.assertRejects("KEEL-002", "handoffs")

    def test_rejects_handoff_with_invalid_header(self):
        self.patch("KEEL-002", "### 2026-12-13T11:00:00-03:00 · local_ab12 · orchestrator · F1", "### ontem · alguém")
        self.assertRejects("KEEL-002", "handoffs")

    def test_rejects_until_without_timezone(self):
        self.patch("KEEL-002", '"2026-12-13T16:00:00-03:00"', '"2026-12-13T16:00:00"')
        found = self.find("KEEL-002", "claims")
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0].level, "error")
        self.assertIn("until", found[0].message)

    def test_rejects_updated_without_timezone(self):
        self.patch("PLATFORM-001", 'updated: "2026-12-13T10:00:00-03:00"', 'updated: "2026-12-13T10:00:00"')
        self.assertRejects("PLATFORM-001", "updated")

    def test_accepts_created_as_date(self):
        self.patch("PLATFORM-001", 'created: "2026-12-13T10:00:00-03:00"', "created: 2026-12-13")
        self.assertEqual(self.issues(), [])

    def test_rejects_created_as_naive_datetime(self):
        self.patch("PLATFORM-001", 'created: "2026-12-13T10:00:00-03:00"', 'created: "2026-12-13T10:00"')
        self.assertRejects("PLATFORM-001", "created")

    def test_rejects_created_as_invalid_date(self):
        self.patch("PLATFORM-001", 'created: "2026-12-13T10:00:00-03:00"', "created: 2026-13-45")
        self.assertRejects("PLATFORM-001", "created")

    def test_card_with_url_evidence_survives_a_round_trip(self):
        url = "https://github.com/orla-bank/x/pull/1?a=1&b=2#frag"
        self.patch("KEEL-003", "pull/1]", "pull/1, %s]" % url)
        card = Board.load(self.root).cards["KEEL-003"]
        again = Card.parse_text(card.to_text(), card.path)
        self.assertEqual(again.meta["evidence"][1], url)
        self.assertEqual(again.meta, card.meta)

    def test_rejects_claims_mixing_whole_card_and_front(self):
        self.patch(
            "KEEL-002",
            "blocked_by:",
            "  - by: l-furquim\n    session: s2\n    front: \"\"\n    until: \"2026-12-13T16:00:00-03:00\"\nblocked_by:",
        )
        self.assertRejects("KEEL-002", "claims")

    def test_rejects_claim_on_missing_front(self):
        self.patch("KEEL-002", "    front: F1\n", "    front: F7\n")
        self.assertRejects("KEEL-002", "claims")

    def test_rejects_unknown_owner(self):
        self.patch("KEEL-002", "owner: l-furquim", "owner: ninguem")
        self.assertRejects("KEEL-002", "owner")

    def test_rejects_claim_by_unknown_person(self):
        self.patch("KEEL-002", "by: orchestrator", "by: ninguem")
        self.assertRejects("KEEL-002", "claims")

    def test_rejects_secret_patterns(self):
        secrets = {
            "-----BEGIN RSA PRIVATE KEY-----": "private key",
            "ghp_" + "a" * 36: "github token",
            "github_pat_" + "B" * 30: "github pat",
            "AKIA" + "A" * 16: "aws key",
            "123.456.789-09": "cpf",
            "12.345.678/0001-95": "cnpj",
        }
        path = self.card_file("PLATFORM-001")
        original = path.read_text(encoding="utf-8")
        for secret in secrets:
            with self.subTest(secret=secret[:12]):
                path.write_text(original, encoding="utf-8")
                self.patch("PLATFORM-001", "Sem dependências.", "Sem dependências. " + secret)
                self.assertRejects("PLATFORM-001", "text")

    def test_expired_doing_is_warning_only(self):
        self.patch("KEEL-002", '"2026-12-13T16:00:00-03:00"', '"2026-12-13T08:00:00-03:00"')
        issues = self.issues()
        self.assertEqual([(i.level, i.card_id, i.field) for i in issues], [("warning", "KEEL-002", "claims")])

    def test_claim_alive_compares_until_with_now(self):
        self.assertTrue(claim_alive({"until": "2026-12-13T16:00:00-03:00"}, NOW))
        self.assertFalse(claim_alive({"until": "2026-12-13T11:00:00-03:00"}, NOW))
        self.assertFalse(claim_alive({"until": "2026-12-13T16:00:00"}, NOW))
        self.assertFalse(claim_alive({"until": "garbage"}, NOW))
        self.assertFalse(claim_alive({}, NOW))

    def test_issue_is_a_value_object(self):
        self.assertEqual(Issue("error", "A-1", "id", "x"), Issue("error", "A-1", "id", "x"))


class RealProductsFileTest(unittest.TestCase):
    def test_loads_the_thirteen_products_and_the_people(self):
        board = Board.load(Path(__file__).resolve().parent.parent)
        self.assertEqual(len(board.products), 13)
        self.assertEqual(board.products["ocean"].repos, ["payments"])
        self.assertIn("platform-card-vault", board.products["sail"].repos)
        self.assertIn("platform-card-vault", board.products["coral"].repos)
        self.assertEqual(board.products["platform"].title, "Plataforma")
        self.assertEqual(board.people["l-furquim"].kind, "human")
        self.assertEqual(board.people["orchestrator"].kind, "agent")
        prefixes = [product.prefix for product in board.products.values()]
        self.assertEqual(len(prefixes), len(set(prefixes)))
