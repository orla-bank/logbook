from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from .card import Card, CardFormatError


@dataclass
class Product:
    slug: str
    prefix: str
    title: str
    modules: list
    repos: list


@dataclass
class Person:
    login: str
    email: str
    kind: str


class Board:
    def __init__(self, root: Path, products: dict, people: dict, cards: dict, load_errors: list):
        self.root = root
        self.products = products
        self.people = people
        self.cards = cards
        self.load_errors = load_errors

    @classmethod
    def load(cls, root) -> "Board":
        root = Path(root)
        data = json.loads((root / "products.yml").read_text(encoding="utf-8"))
        products = {
            item["slug"]: Product(
                item["slug"], item["prefix"], item.get("title", ""),
                list(item.get("modules", [])), list(item.get("repos", [])),
            )
            for item in data.get("products", [])
        }
        people = {
            item["login"]: Person(item["login"], item.get("email", ""), item.get("kind", "human"))
            for item in data.get("people", [])
        }
        cards: dict = {}
        load_errors: list = []
        for path in sorted((root / "products").glob("*/cards/*.md")):
            try:
                card = Card.read_file(path)
            except (CardFormatError, UnicodeDecodeError) as error:
                load_errors.append((path, str(error)))
                continue
            card_id = str(card.meta.get("id") or path.stem)
            if card_id in cards:
                load_errors.append((path, "duplicate card id %s" % card_id))
                continue
            cards[card_id] = card
        return cls(root, products, people, cards, load_errors)

    def card_path(self, product: str, card_id: str) -> Path:
        return self.root / "products" / product / "cards" / (card_id + ".md")

    def next_number(self, product: str) -> int:
        prefix = self.products[product].prefix
        pattern = re.compile(r"^%s-(\d+)$" % re.escape(prefix))
        highest = 0
        names = list(self.cards)
        names.extend(path.stem for path in (self.root / "products" / product / "cards").glob("*.md"))
        for name in names:
            match = pattern.match(name)
            if match:
                highest = max(highest, int(match.group(1)))
        return highest + 1
