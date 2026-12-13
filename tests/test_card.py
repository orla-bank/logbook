from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.lb.card import Card, CardFormatError, HANDOFF_FIELDS

SAMPLE = """---
id: KEEL-001
title: "Ledger: título com # e acento ção"
product: keel
type: feature
status: doing
priority: p1
size: m
tags: [money]
repos: [keel-ledger]
modules: []
legacy: []
epic: ""
depends_on: []
owner: ""
blocked_by: ""
reason: ""
evidence: []
created: "2026-12-13T10:00:00+00:00"
updated: "2026-12-13T10:00:00+00:00"
---

## Objetivo

Postar journals.

## Critério de aceite

- [x] a
- [ ] b

## Contexto

Nada.

## Frentes

### F1 · Base
- arquivos: services/keel-ledger/a, services/keel-ledger/b
- depende de: —
- [x] feito

### F2 · Topo
- arquivos: services/keel-ledger/c
- depende de: F1
- [ ] feito

## Handoffs

### 2026-12-13T10:00:00Z · s1 · human
- Feito: primeiro
- Estado: ok
- Decisões: nenhuma
- Próximo passo: seguir com F1
- Não fazer: nada

### 2026-12-13T11:00:00+00:00 · s2 · agent · F1
- Feito: segundo
- Estado: ok
- Decisões: nenhuma
- Próximo passo: F2
- Não fazer: nada
"""


def parse(text: str = SAMPLE) -> Card:
    return Card.parse_text(text, Path("KEEL-001.md"))


class CardTest(unittest.TestCase):
    def test_parses_sections_fronts_and_handoffs(self):
        card = parse()
        fronts = card.fronts()
        self.assertEqual(["F1", "F2"], [f.id for f in fronts])
        self.assertEqual(["services/keel-ledger/a", "services/keel-ledger/b"], fronts[0].files)
        self.assertEqual([], fronts[0].depends)
        self.assertTrue(fronts[0].done)
        self.assertEqual(["F1"], fronts[1].depends)
        self.assertFalse(fronts[1].done)
        handoffs = card.handoffs()
        self.assertEqual(2, len(handoffs))
        self.assertIsNone(handoffs[0].front)
        self.assertEqual("F1", handoffs[1].front)
        self.assertEqual("seguir com F1", handoffs[0].fields["Próximo passo"])
        self.assertEqual(HANDOFF_FIELDS, list(handoffs[0].fields))
        self.assertIsNotNone(handoffs[0].at.tzinfo)
        self.assertEqual("Postar journals.", card.section("Objetivo"))
        self.assertIsNone(parse(SAMPLE.replace("## Frentes", "## Outra")).section("Frentes"))

    def test_scalar_title_survives_roundtrip(self):
        card = parse()
        self.assertEqual("Ledger: título com # e acento ção", card.meta["title"])
        self.assertEqual("", card.meta["epic"])
        self.assertEqual(["money"], card.meta["tags"])

    def test_acceptance_items_reads_checkboxes(self):
        self.assertEqual([(True, "a"), (False, "b")], parse().acceptance_items())

    def test_crlf_and_bom_read_as_lf(self):
        raw = "﻿" + SAMPLE.replace("\n", "\r\n")
        card = parse(raw)
        text = card.to_text()
        self.assertNotIn("\r", text)
        self.assertFalse(text.startswith("﻿"))
        self.assertEqual(SAMPLE, text)

    def test_append_handoff_goes_to_end_of_handoffs(self):
        card = parse()
        card.append_handoff("### 2026-12-13T12:00:00Z · s3 · human\n- Feito: x\n- Estado: x\n- Decisões: x\n- Próximo passo: x\n- Não fazer: x\n")
        handoffs = card.handoffs()
        self.assertEqual(3, len(handoffs))
        self.assertEqual("s3", handoffs[2].session)
        self.assertTrue(card.to_text().endswith("- Não fazer: x\n"))
        self.assertIn("- Não fazer: nada\n\n### 2026-12-13T12:00:00Z", card.to_text())

    def test_append_handoff_creates_missing_section(self):
        card = parse(SAMPLE[:SAMPLE.index("## Handoffs")].rstrip("\n") + "\n")
        self.assertEqual([], card.handoffs())
        card.append_handoff("### 2026-12-13T12:00:00Z · s3 · human\n- Feito: x\n- Estado: x\n- Decisões: x\n- Próximo passo: x\n- Não fazer: x")
        self.assertEqual(1, len(card.handoffs()))

    def test_roundtrip_preserves_body_bytes(self):
        self.assertEqual(SAMPLE, parse().to_text())

    def test_empty_value_loads_as_empty_string(self):
        card = parse(SAMPLE.replace('epic: ""', "epic:"))
        self.assertEqual("", card.meta["epic"])

    def test_missing_frontmatter_markers_raise(self):
        with self.assertRaises(CardFormatError):
            parse("# sem frontmatter\n")
        with self.assertRaises(CardFormatError):
            parse("---\nid: A\n")

    def test_invalid_yaml_raises_card_error(self):
        with self.assertRaises(CardFormatError):
            parse("---\nid A\n---\n")

    def test_read_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "KEEL-001.md"
            path.write_text(SAMPLE, encoding="utf-8")
            self.assertEqual("KEEL-001", Card.read_file(path).meta["id"])


if __name__ == "__main__":
    unittest.main()
