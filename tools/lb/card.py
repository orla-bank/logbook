from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional

from . import yamlish

FIELD_ORDER = [
    "id", "title", "product", "type", "status", "priority", "size", "tags",
    "repos", "modules", "legacy", "epic", "depends_on", "owner", "claims",
    "blocked_by", "reason", "evidence", "created", "updated",
]

LIST_FIELDS = ("tags", "repos", "modules", "legacy", "depends_on", "evidence", "claims")

HANDOFF_FIELDS = ["Feito", "Estado", "Decisões", "Próximo passo", "Não fazer"]

_SEPARATOR = " · "
_FRONT_HEADER = re.compile(r"^### (F\d+) · (.+)$")
_CHECKBOX = re.compile(r"^- \[([ xX])\] (.*)$")
_FIELD_LINE = re.compile(r"^- (%s):(.*)$" % "|".join(re.escape(f) for f in HANDOFF_FIELDS))


class CardFormatError(ValueError):
    pass


@dataclass
class Front:
    id: str
    title: str
    files: list
    depends: list
    done: bool


@dataclass
class Handoff:
    at: datetime
    session: str
    by: str
    front: Optional[str]
    fields: dict
    raw: str


def parse_timestamp(text: str) -> datetime:
    value = text.strip()
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    return datetime.fromisoformat(value)


def _normalize(text: str) -> str:
    if text.startswith("﻿"):
        text = text[1:]
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _split_frontmatter(text: str, path: Path):
    lines = text.split("\n")
    if lines[0] != "---":
        raise CardFormatError("%s: the file must start with ---" % path)
    for index in range(1, len(lines)):
        if lines[index] == "---":
            return "\n".join(lines[1:index]), "\n".join(lines[index + 1:])
    raise CardFormatError("%s: the frontmatter is not closed with ---" % path)


def _coerce_meta(meta: dict) -> dict:
    for key, value in meta.items():
        if key not in LIST_FIELDS and value == []:
            meta[key] = ""
    return meta


def _split_blocks(lines: list, prefix: str) -> list:
    blocks = []
    current = None
    for line in lines:
        if line.startswith(prefix):
            current = [line]
            blocks.append(current)
        elif current is not None:
            current.append(line)
    return blocks


def _split_csv(text: str) -> list:
    value = text.strip()
    if not value or value == "—":
        return []
    return [part.strip() for part in value.split(",") if part.strip()]


def _parse_front(block: list, path: Path) -> Front:
    match = _FRONT_HEADER.match(block[0])
    if not match:
        raise CardFormatError("%s: invalid front header: %s" % (path, block[0]))
    files: list = []
    depends: list = []
    done = False
    for line in block[1:]:
        if line.startswith("- arquivos:"):
            files = _split_csv(line[len("- arquivos:"):])
        elif line.startswith("- depende de:"):
            depends = _split_csv(line[len("- depende de:"):])
        else:
            box = _CHECKBOX.match(line)
            if box and box.group(2).strip() == "feito":
                done = box.group(1) in "xX"
    return Front(match.group(1), match.group(2).strip(), files, depends, done)


def _parse_handoff(block: list, path: Path) -> Handoff:
    header = block[0][len("### "):]
    parts = header.split(_SEPARATOR)
    if len(parts) < 3 or len(parts) > 4:
        raise CardFormatError("%s: invalid handoff header: %s" % (path, block[0]))
    try:
        at = parse_timestamp(parts[0])
    except ValueError:
        raise CardFormatError("%s: invalid handoff timestamp: %s" % (path, parts[0]))
    fields: dict = {}
    current = None
    for line in block[1:]:
        match = _FIELD_LINE.match(line)
        if match:
            current = match.group(1)
            fields[current] = match.group(2).strip()
        elif current is not None and line.strip():
            fields[current] = (fields[current] + "\n" + line.strip()).strip()
    front = parts[3].strip() if len(parts) == 4 else None
    return Handoff(at, parts[1].strip(), parts[2].strip(), front, fields, "\n".join(block).strip("\n"))


class Card:
    def __init__(self, path: Path, meta: dict, body: str, source: str = ""):
        self.path = Path(path)
        self.meta = meta
        self.body = body
        self.source = source

    @classmethod
    def read_file(cls, path) -> "Card":
        path = Path(path)
        return cls.parse_text(path.read_text(encoding="utf-8"), path)

    @classmethod
    def parse_text(cls, text: str, path) -> "Card":
        path = Path(path)
        raw_meta, body = _split_frontmatter(_normalize(text), path)
        try:
            meta = _coerce_meta(yamlish.loads(raw_meta))
        except yamlish.YamlishError as error:
            raise CardFormatError("%s: %s" % (path, error))
        return cls(path, meta, body, text)

    def to_text(self) -> str:
        return "---\n" + yamlish.dumps(self.meta, FIELD_ORDER) + "---\n" + self.body

    def _section_bounds(self, name: str):
        lines = self.body.split("\n")
        heading = "## " + name
        start = None
        for index, line in enumerate(lines):
            if line.rstrip() == heading:
                start = index
                break
        if start is None:
            return lines, None, None
        end = len(lines)
        for index in range(start + 1, len(lines)):
            if lines[index].startswith("## "):
                end = index
                break
        return lines, start, end

    def section(self, name: str) -> Optional[str]:
        lines, start, end = self._section_bounds(name)
        if start is None:
            return None
        return "\n".join(lines[start + 1:end]).strip("\n")

    def acceptance_items(self) -> list:
        text = self.section("Critério de aceite") or ""
        items = []
        for line in text.split("\n"):
            match = _CHECKBOX.match(line)
            if match:
                items.append((match.group(1) in "xX", match.group(2).strip()))
        return items

    def fronts(self) -> list:
        text = self.section("Frentes")
        if not text:
            return []
        return [_parse_front(block, self.path) for block in _split_blocks(text.split("\n"), "### ")]

    def handoffs(self) -> list:
        text = self.section("Handoffs")
        if not text:
            return []
        return [_parse_handoff(block, self.path) for block in _split_blocks(text.split("\n"), "### ")]

    def append_handoff(self, text: str) -> None:
        lines, start, end = self._section_bounds("Handoffs")
        entry = text.strip("\n").split("\n")
        if start is None:
            head = self.body.rstrip("\n")
            prefix = head + "\n\n" if head else ""
            self.body = prefix + "## Handoffs\n\n" + "\n".join(entry) + "\n"
            return
        kept = lines[:end]
        while kept and kept[-1] == "":
            kept.pop()
        tail = lines[end:]
        merged = kept + [""] + entry
        if tail:
            self.body = "\n".join(merged + [""] + tail)
        else:
            self.body = "\n".join(merged) + "\n"
