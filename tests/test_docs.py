from __future__ import annotations

import json
import re
import unittest
from datetime import datetime
from pathlib import Path

from tools.lb.board import Board
from tools.lb.validate import PRIORITIES, SIZES, STATUSES, TAGS, TYPES, validate_board

REPO = Path(__file__).parent.parent


class DocsTest(unittest.TestCase):
    def test_schema_enums_match_code(self):
        schema = json.loads((REPO / "schema" / "card.schema.json").read_text(encoding="utf-8"))
        properties = schema["properties"]
        self.assertEqual(properties["type"]["enum"], TYPES)
        self.assertEqual(properties["status"]["enum"], STATUSES)
        self.assertEqual(properties["priority"]["enum"], PRIORITIES + [""])
        self.assertEqual(properties["size"]["enum"], SIZES + [""])
        self.assertEqual(properties["tags"]["items"]["enum"], TAGS)

    def test_agents_md_max_80_lines(self):
        self.assertLessEqual(len((REPO / "AGENTS.md").read_text(encoding="utf-8").splitlines()), 80)

    def test_briefs_max_40_lines_and_absolute_links(self):
        briefs = sorted((REPO / "products").glob("*/BRIEF.md"))
        self.assertEqual(len(briefs), 13)
        for brief in briefs:
            text = brief.read_text(encoding="utf-8")
            self.assertLessEqual(len(text.splitlines()), 40, brief)
            for link in re.findall(r"\]\(([^)]+)\)", text):
                self.assertTrue(link.startswith("https://"), "%s: %s" % (brief, link))

    def test_real_board_is_clean(self):
        now = datetime.fromisoformat("2026-12-13T12:00:00-03:00")
        errors = [issue for issue in validate_board(Board.load(REPO), now) if issue.level == "error"]
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
