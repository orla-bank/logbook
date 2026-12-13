from __future__ import annotations

import shutil
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from tools.lb.board import Board
from tools.lb.site import build_site

FIXTURE = Path(__file__).parent / "fixtures" / "board"
NOW = datetime.fromisoformat("2026-12-13T12:00:00-03:00")


class SiteTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        shutil.copytree(FIXTURE, self.tmp / "board")
        self.root = self.tmp / "board"

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def build_page(self, now: datetime = NOW) -> str:
        build_site(Board.load(self.root), self.tmp / "_site", "orla-bank/logbook", now)
        return (self.tmp / "_site" / "index.html").read_text(encoding="utf-8")

    def test_index_has_columns_and_cards(self):
        page = self.build_page()
        for label in ("Backlog", "Pronto", "Fazendo", "Revisão", "Bloqueado", "Feito", "Cancelado"):
            self.assertIn(label, page)
        self.assertIn("KEEL-1", page)

    def test_card_has_view_and_edit_links(self):
        page = self.build_page()
        self.assertIn("https://github.com/orla-bank/logbook/edit/main/products/keel/cards/KEEL-1.md", page)
        self.assertIn("https://github.com/orla-bank/logbook/blob/main/products/keel/cards/KEEL-1.md", page)

    def test_escapes_html_in_title(self):
        card = self.root / "products" / "keel" / "cards" / "KEEL-1.md"
        text = card.read_text(encoding="utf-8")
        start = text.index("title:")
        end = text.index("\n", start)
        card.write_text(text[:start] + 'title: "<script>alert(1)</script>"' + text[end:], encoding="utf-8")
        page = self.build_page()
        self.assertNotIn("<script>alert(1)</script>", page)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", page)

    def test_marks_stale_claim(self):
        page = self.build_page(datetime.fromisoformat("2030-01-01T00:00:00-03:00"))
        self.assertIn("parado: claim vencido", page)


if __name__ == "__main__":
    unittest.main()
