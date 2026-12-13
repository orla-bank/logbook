from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional

from .board import Board
from .card import Card, CardFormatError, HANDOFF_FIELDS, parse_timestamp

TYPES = ["feature", "bug", "chore", "spike", "migration", "epic", "decision"]
STATUSES = ["backlog", "ready", "doing", "review", "blocked", "done", "cancelled"]
PRIORITIES = ["p0", "p1", "p2", "p3"]
SIZES = ["s", "m", "l"]
TAGS = [
    "migration", "contract", "money", "tenancy", "security",
    "regulatory", "needs-decision", "docs", "infra",
]
SHARED_REPOS = ["orla", "apis", "platform", "edge", "dev", "e2e", "deploy", "infra"]
MAX_CRITERIA = 7
WIDE_PRODUCT = "ocean"

SECRET_PATTERNS = [
    ("private key", re.compile(r"-----BEGIN .*PRIVATE KEY-----")),
    ("github token", re.compile(r"(?:ghp_|github_pat_)\w+")),
    ("aws access key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("cpf", re.compile(r"\d{3}\.\d{3}\.\d{3}-\d{2}")),
    ("cnpj", re.compile(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}")),
]


@dataclass
class Issue:
    level: str
    card_id: str
    field: str
    message: str


def check_timestamp(value) -> Optional[str]:
    try:
        moment = parse_timestamp(str(value))
    except ValueError:
        return "is not an ISO 8601 timestamp: %r" % (value,)
    if moment.tzinfo is None:
        return "has no timezone: %r" % (value,)
    return None


def check_created(value) -> Optional[str]:
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(value)):
        try:
            datetime.strptime(str(value), "%Y-%m-%d")
            return None
        except ValueError:
            return "is not a valid date: %r" % (value,)
    return check_timestamp(value)


def claim_alive(claim: dict, now: datetime) -> bool:
    try:
        until = parse_timestamp(str(claim.get("until", "")))
    except ValueError:
        return False
    if until.tzinfo is None:
        return False
    return until > now


def to_list(value) -> list:
    if isinstance(value, list):
        return value
    if value in ("", None):
        return []
    return [value]


def check_paths_overlap(first: str, second: str) -> bool:
    left = first.strip("/")
    right = second.strip("/")
    return left == right or left.startswith(right + "/") or right.startswith(left + "/")


def collect_reachable(fronts: dict, start: str) -> set:
    seen: set = set()
    pending = list(fronts[start].depends) if start in fronts else []
    while pending:
        current = pending.pop()
        if current in seen:
            continue
        seen.add(current)
        if current in fronts:
            pending.extend(fronts[current].depends)
    return seen


class Validator:
    def __init__(self, board: Board, now: datetime):
        self.board = board
        self.now = now
        self.issues: list = []

    def run(self) -> list:
        for path, message in self.board.load_errors:
            self.report("error", path.stem, "file", message)
            self.scan_secrets(path.stem, path.read_text(encoding="utf-8", errors="replace"))
        for card_id, card in self.board.cards.items():
            self.check_card(card_id, card)
        return self.issues

    def report(self, level: str, card_id: str, field: str, message: str) -> None:
        self.issues.append(Issue(level, card_id, field, message))

    def error(self, card_id: str, field: str, message: str) -> None:
        self.report("error", card_id, field, message)

    def scan_secrets(self, card_id: str, text: str) -> None:
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                self.error(card_id, "text", "contains what looks like a secret or personal document (%s)" % label)

    def check_card(self, card_id: str, card: Card) -> None:
        meta = card.meta
        self.check_identity(card_id, card)
        self.check_enums(card_id, meta)
        self.check_scope(card_id, meta)
        self.check_links(card_id, meta)
        self.check_timestamps(card_id, meta)
        self.check_people(card_id, meta)
        fronts = self.check_fronts(card_id, card)
        self.check_claims(card_id, meta, fronts)
        self.check_acceptance(card_id, card)
        self.check_status(card_id, card)
        self.check_handoffs(card_id, card)
        self.scan_secrets(card_id, card.path.read_text(encoding="utf-8", errors="replace"))

    def check_identity(self, card_id: str, card: Card) -> None:
        meta = card.meta
        folder = card.path.parent.parent.name
        product = self.board.products.get(str(meta.get("product", "")))
        if product is None:
            self.error(card_id, "product", "unknown product %r" % (meta.get("product", ""),))
        elif product.slug != folder:
            self.error(card_id, "product", "product %r does not match the folder %r" % (product.slug, folder))
        if card.path.stem != card_id:
            self.error(card_id, "id", "id does not match the file name %s" % card.path.name)
        folder_product = self.board.products.get(folder)
        if folder_product is not None and not re.match(r"^%s-\d+$" % re.escape(folder_product.prefix), card_id):
            self.error(card_id, "id", "id must look like %s-<number>" % folder_product.prefix)

    def check_enums(self, card_id: str, meta: dict) -> None:
        allowed = {"type": TYPES, "status": STATUSES, "priority": PRIORITIES + [""], "size": SIZES}
        for field, values in allowed.items():
            if str(meta.get(field, "")) not in values:
                self.error(card_id, field, "%s must be one of %s" % (field, ", ".join(v for v in values if v)))
        for tag in to_list(meta.get("tags")):
            if tag not in TAGS:
                self.error(card_id, "tags", "unknown tag %r" % (tag,))

    def check_scope(self, card_id: str, meta: dict) -> None:
        product = self.board.products.get(str(meta.get("product", "")))
        if product is None:
            return
        allowed = set(product.repos) | set(SHARED_REPOS)
        if product.slug == WIDE_PRODUCT:
            for other in self.board.products.values():
                allowed |= set(other.repos)
        for repo in to_list(meta.get("repos")):
            if repo not in allowed:
                self.error(card_id, "repos", "repo %r does not belong to %s or to the shared repos" % (repo, product.slug))
        for module in to_list(meta.get("modules")):
            if module not in product.modules:
                self.error(card_id, "modules", "module %r does not belong to %s" % (module, product.slug))

    def check_links(self, card_id: str, meta: dict) -> None:
        epic = str(meta.get("epic", "") or "")
        if meta.get("type") == "epic" and epic:
            self.error(card_id, "epic", "an epic cannot have an epic")
        elif epic:
            target = self.board.cards.get(epic)
            if target is None:
                self.error(card_id, "epic", "epic %s does not exist" % epic)
            elif target.meta.get("type") != "epic":
                self.error(card_id, "epic", "%s is not a card of type epic" % epic)
        for dependency in to_list(meta.get("depends_on")):
            if dependency not in self.board.cards:
                self.error(card_id, "depends_on", "dependency %s does not exist" % dependency)

    def check_timestamps(self, card_id: str, meta: dict) -> None:
        for field, check in (("created", check_created), ("updated", check_timestamp)):
            problem = check(meta.get(field, ""))
            if problem:
                self.error(card_id, field, "%s %s" % (field, problem))

    def check_people(self, card_id: str, meta: dict) -> None:
        owner = str(meta.get("owner", "") or "")
        if owner and owner not in self.board.people:
            self.error(card_id, "owner", "owner %r is not in people" % owner)

    def check_fronts(self, card_id: str, card: Card) -> dict:
        try:
            fronts = card.fronts()
        except CardFormatError as error:
            self.error(card_id, "frentes", str(error))
            return {}
        if card.meta.get("size") == "l" and not fronts:
            self.error(card_id, "frentes", "a card of size l needs a ## Frentes section with at least one front")
        by_id: dict = {}
        for front in fronts:
            if front.id in by_id:
                self.error(card_id, "frentes", "duplicate front id %s" % front.id)
            by_id[front.id] = front
        for front in fronts:
            for dependency in front.depends:
                if dependency not in by_id:
                    self.error(card_id, "frentes", "%s depends on the unknown front %s" % (front.id, dependency))
        self.check_front_overlap(card_id, fronts, by_id)
        return by_id

    def check_front_overlap(self, card_id: str, fronts: list, by_id: dict) -> None:
        reach = {front.id: collect_reachable(by_id, front.id) for front in fronts}
        for index, first in enumerate(fronts):
            for second in fronts[index + 1:]:
                if first.id == second.id:
                    continue
                if second.id in reach[first.id] or first.id in reach[second.id]:
                    continue
                for left in first.files:
                    for right in second.files:
                        if check_paths_overlap(left, right):
                            self.error(
                                card_id, "frentes",
                                "%s and %s overlap on %s / %s without depending on each other" % (first.id, second.id, left, right),
                            )

    def check_claims(self, card_id: str, meta: dict, fronts: dict) -> None:
        claims = to_list(meta.get("claims"))
        whole = False
        partial = False
        for claim in claims:
            if not isinstance(claim, dict):
                self.error(card_id, "claims", "each claim must be a map with by, session, front and until")
                continue
            by = str(claim.get("by", "") or "")
            if by not in self.board.people:
                self.error(card_id, "claims", "claim by %r is not in people" % by)
            problem = check_timestamp(claim.get("until", ""))
            if problem:
                self.error(card_id, "claims", "claim until %s" % problem)
            front = str(claim.get("front", "") or "")
            if front:
                partial = True
                if front not in fronts:
                    self.error(card_id, "claims", "claim on the unknown front %s" % front)
            else:
                whole = True
        if whole and partial:
            self.error(card_id, "claims", "claims cannot mix the whole card and a front")
        dicts = [claim for claim in claims if isinstance(claim, dict)]
        if meta.get("status") == "doing" and dicts and not any(claim_alive(c, self.now) for c in dicts):
            self.report("warning", card_id, "claims", "every claim has expired; the card looks stalled")

    def check_acceptance(self, card_id: str, card: Card) -> None:
        items = card.acceptance_items()
        wide = card.meta.get("size") == "l" or card.meta.get("type") == "epic"
        if len(items) > MAX_CRITERIA and not wide:
            self.error(card_id, "acceptance", "more than %d acceptance criteria needs size l or type epic" % MAX_CRITERIA)

    def check_status(self, card_id: str, card: Card) -> None:
        meta = card.meta
        status = meta.get("status")
        items = card.acceptance_items()
        claims = to_list(meta.get("claims"))
        evidence = to_list(meta.get("evidence"))
        if status == "ready" and not items:
            self.error(card_id, "acceptance", "a ready card needs at least one acceptance criterion")
        if status == "doing" and not claims:
            self.error(card_id, "claims", "a doing card needs a claim")
        if status in ("review", "done") and not evidence:
            self.error(card_id, "evidence", "a %s card needs evidence" % status)
        if status == "blocked" and not str(meta.get("blocked_by", "") or ""):
            self.error(card_id, "blocked_by", "a blocked card needs blocked_by")
        if status == "done" and any(not checked for checked, _ in items):
            self.error(card_id, "acceptance", "a done card cannot have unchecked criteria")
        if status in ("done", "cancelled") and claims:
            self.error(card_id, "claims", "a %s card cannot have claims" % status)
        if status == "cancelled" and not str(meta.get("reason", "") or ""):
            self.error(card_id, "reason", "a cancelled card needs a reason")

    def check_handoffs(self, card_id: str, card: Card) -> None:
        try:
            handoffs = card.handoffs()
        except CardFormatError as error:
            self.error(card_id, "handoffs", str(error))
            return
        for handoff in handoffs:
            missing = [name for name in HANDOFF_FIELDS if name not in handoff.fields]
            if missing:
                self.error(
                    card_id, "handoffs",
                    "handoff of %s lacks: %s" % (handoff.at.isoformat(), ", ".join(missing)),
                )


def validate_board(board: Board, now: datetime) -> list:
    return Validator(board, now).run()


ALLOWED_TRANSITIONS = {
    ("backlog", "ready"), ("ready", "doing"), ("doing", "review"), ("review", "done"),
    ("review", "doing"), ("doing", "ready"),
    ("blocked", "doing"), ("doing", "blocked"), ("blocked", "ready"), ("ready", "blocked"),
}


def validate_change(before: Optional[Card], after: Optional[Card]) -> list:
    if before is None:
        return []
    card_id = str(before.meta.get("id") or before.path.stem)
    if after is None:
        return [Issue("error", card_id, "file", "a card cannot be deleted; cancel it instead")]
    issues: list = []
    for field in ("id", "product"):
        if before.meta.get(field) != after.meta.get(field):
            issues.append(Issue(
                "error", card_id, field,
                "%s cannot change: %r became %r" % (field, before.meta.get(field), after.meta.get(field)),
            ))
    old_status = str(before.meta.get("status", ""))
    new_status = str(after.meta.get("status", ""))
    if old_status != new_status and new_status != "cancelled" and (old_status, new_status) not in ALLOWED_TRANSITIONS:
        issues.append(Issue("error", card_id, "status", "status cannot go from %s to %s" % (old_status, new_status)))
    issues.extend(check_handoff_history(card_id, before, after))
    return issues


def check_handoff_history(card_id: str, before: Card, after: Card) -> list:
    try:
        old = [handoff.raw for handoff in before.handoffs()]
        new = [handoff.raw for handoff in after.handoffs()]
    except CardFormatError:
        return []
    if new[:len(old)] != old:
        return [Issue("error", card_id, "handoffs", "old handoffs must stay unchanged and in order; add new ones only at the end")]
    return []


def run_git(repo_root: Path, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=str(repo_root), check=True, capture_output=True, text=True)
    return result.stdout


def is_card_path(path: str) -> bool:
    parts = path.split("/")
    return len(parts) == 4 and parts[0] == "products" and parts[2] == "cards" and parts[3].endswith(".md")


def validate_against_ref(board: Board, repo_root: Path, base_ref: str) -> list:
    repo_root = Path(repo_root)
    listing = run_git(repo_root, "diff", "--name-status", "--no-renames", "--diff-filter=ACDMR", base_ref, "--", "products")
    issues: list = []
    for line in listing.splitlines():
        status, _, path = line.partition("\t")
        if not is_card_path(path):
            continue
        card_id = Path(path).stem
        if status.startswith("A"):
            continue
        try:
            old_text = run_git(repo_root, "show", "%s:%s" % (base_ref, path))
            before = Card.parse_text(old_text, repo_root / path)
        except (subprocess.CalledProcessError, CardFormatError) as error:
            issues.append(Issue("error", card_id, "file", "cannot read the previous version of %s: %s" % (path, error)))
            continue
        card_id = str(before.meta.get("id") or card_id)
        after = None
        if (repo_root / path).exists():
            target = (repo_root / path).resolve()
            after = next((c for c in board.cards.values() if c.path.resolve() == target), None)
            if after is None:
                continue
        issues.extend(validate_change(before, after))
    return issues
