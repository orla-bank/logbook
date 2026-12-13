from __future__ import annotations

import copy
from datetime import datetime, timedelta, timezone
from typing import Optional

from .board import Board
from .card import HANDOFF_FIELDS, Card, CardFormatError, parse_timestamp
from .validate import claim_alive, to_list, validate_board, validate_change

CLAIM_HOURS = 4
TAKE_FROM = ("ready", "doing")
CLOSED = ("done", "cancelled")
PRIORITY_RANK = {"p0": 0, "p1": 1, "p2": 2, "p3": 3}


class CommandError(Exception):
    pass


def check_now(now: datetime) -> None:
    if now is None or now.tzinfo is None or now.utcoffset() is None:
        raise CommandError("now must carry a timezone")


def format_moment(moment: datetime) -> str:
    return moment.isoformat(timespec="minutes")


def find_card(board: Board, card_id: str) -> Card:
    card = board.cards.get(card_id)
    if card is None:
        raise CommandError("card %s não existe" % card_id)
    return card


def copy_card(card: Card) -> Card:
    return Card(card.path, copy.deepcopy(card.meta), card.body)


def set_claims(card: Card, claims: list) -> None:
    if claims:
        card.meta["claims"] = claims
    else:
        card.meta.pop("claims", None)


def read_claims(card: Card) -> list:
    return [claim for claim in to_list(card.meta.get("claims")) if isinstance(claim, dict)]


def read_front(claim: dict) -> str:
    return str(claim.get("front", "") or "")


def write_card(card: Card) -> None:
    card.path.parent.mkdir(parents=True, exist_ok=True)
    with open(card.path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(card.to_text())
    card.source = card.to_text()


def save_card(board: Board, card_id: str, after: Card, now: datetime, before: Optional[Card] = None) -> list:
    after.meta["updated"] = format_moment(now)
    previous = board.cards.get(card_id)
    issues = validate_change(before, after) if before is not None else []
    board.cards[card_id] = after
    issues = [
        issue for issue in issues + validate_board(board, now)
        if issue.level == "error" and issue.card_id == card_id
    ]
    if issues:
        if previous is None:
            del board.cards[card_id]
        else:
            board.cards[card_id] = previous
        details = "; ".join("%s.%s: %s" % (issue.card_id, issue.field, issue.message) for issue in issues)
        raise CommandError("%s não foi gravado: %s" % (card_id, details))
    write_card(after)
    return [after.path]


def new_card(board: Board, product: str, title: str, type: str = "feature", status: str = "backlog",
             who: str = "", now: Optional[datetime] = None) -> tuple:
    check_now(now)
    if product not in board.products:
        raise CommandError("produto %s não existe" % product)
    if who not in board.people:
        raise CommandError("%s não está em people" % who)
    card_id = "%s-%d" % (board.products[product].prefix, board.next_number(product))
    template = Card.read_file(board.root / "templates" / "card.md")
    card = Card(board.card_path(product, card_id), template.meta, template.body)
    card.meta.update({
        "id": card_id, "title": title, "product": product, "type": type, "status": status,
        "priority": "p2", "size": "m", "owner": who, "created": now.date().isoformat(),
    })
    return card_id, save_card(board, card_id, card, now)


def check_other_target(claim: dict, target: str) -> bool:
    front = read_front(claim)
    return bool(front) and bool(target) and front != target


def check_own_claim(claim: dict, who: str, session: str) -> bool:
    return str(claim.get("by", "")) == who and str(claim.get("session", "")) == session


def take(board: Board, id: str, who: str, session: str, front: Optional[str] = None,
         hours: int = CLAIM_HOURS, now: Optional[datetime] = None) -> list:
    check_now(now)
    card = find_card(board, id)
    status = card.meta.get("status")
    if status not in TAKE_FROM:
        raise CommandError("%s está em %s; só se pega card em ready ou doing" % (id, status))
    if front and front not in [item.id for item in card.fronts()]:
        raise CommandError("%s não tem a frente %s" % (id, front))
    target = front or ""
    live = [claim for claim in read_claims(card) if claim_alive(claim, now)]
    for claim in live:
        if check_own_claim(claim, who, session):
            continue
        other = read_front(claim)
        if other == target or not other or not target:
            raise CommandError("%s já pego por %s até %s" % (id, claim.get("by", ""), claim.get("until", "")))
    after = copy_card(card)
    kept = [claim for claim in live if not check_own_claim(claim, who, session) or check_other_target(claim, target)]
    kept.append({"by": who, "session": session, "front": target, "until": format_moment(now + timedelta(hours=hours))})
    set_claims(after, kept)
    after.meta["status"] = "doing"
    return save_card(board, id, after, now, card)


def release(board: Board, id: str, who: str, front: Optional[str] = None, now: Optional[datetime] = None) -> list:
    check_now(now)
    card = find_card(board, id)
    target = front or ""
    claims = read_claims(card)
    kept = [claim for claim in claims if not (str(claim.get("by", "")) == who and read_front(claim) == target)]
    if len(kept) == len(claims):
        raise CommandError("%s não tem claim de %s%s" % (id, who, " na frente " + front if front else ""))
    after = copy_card(card)
    set_claims(after, kept)
    if after.meta.get("status") == "doing" and not kept:
        after.meta["status"] = "ready"
    return save_card(board, id, after, now, card)


def move(board: Board, id: str, status: str, who: str, now: Optional[datetime] = None,
         evidence: Optional[str] = None, blocked_by: Optional[str] = None, reason: Optional[str] = None) -> list:
    check_now(now)
    card = find_card(board, id)
    after = copy_card(card)
    after.meta["status"] = status
    if evidence:
        items = list(to_list(after.meta.get("evidence")))
        if evidence not in items:
            items.append(evidence)
        after.meta["evidence"] = items
    if blocked_by is not None:
        after.meta["blocked_by"] = blocked_by
    if reason is not None:
        after.meta["reason"] = reason
    if status in CLOSED:
        set_claims(after, [])
    return save_card(board, id, after, now, card)


def handoff(board: Board, id: str, who: str, session: str, body: str, now: Optional[datetime] = None) -> list:
    check_now(now)
    card = find_card(board, id)
    claims = read_claims(card)
    mine = [claim for claim in claims if check_own_claim(claim, who, session)]
    fronts = [read_front(claim) for claim in mine if read_front(claim) and claim_alive(claim, now)]
    parts = [format_moment(now), session, who] + fronts[:1]
    entry = "### " + " · ".join(parts) + "\n" + body.strip("\n")
    after = copy_card(card)
    after.append_handoff(entry)
    try:
        written = after.handoffs()[-1]
    except CardFormatError as error:
        raise CommandError(str(error))
    missing = [name for name in HANDOFF_FIELDS if name not in written.fields]
    if missing:
        raise CommandError("handoff sem os campos: %s" % ", ".join(missing))
    until = format_moment(now + timedelta(hours=CLAIM_HOURS))
    renewed = [
        dict(claim, until=until) if check_own_claim(claim, who, session) and claim_alive(claim, now) else claim
        for claim in claims
    ]
    set_claims(after, renewed)
    return save_card(board, id, after, now, card)


def read_moment(value, now: datetime) -> datetime:
    try:
        moment = parse_timestamp(str(value))
    except ValueError:
        return datetime.max.replace(tzinfo=now.tzinfo)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=now.tzinfo)
    return moment


def read_priority(card: Card) -> str:
    return str(card.meta.get("priority", "") or "p2")


def rank_card(card: Card, now: datetime) -> tuple:
    return (PRIORITY_RANK.get(read_priority(card), 2), read_moment(card.meta.get("created", ""), now))


def check_ready(board: Board, card: Card, now: datetime) -> bool:
    if card.meta.get("status") != "ready":
        return False
    if "needs-decision" in to_list(card.meta.get("tags")):
        return False
    for dependency in to_list(card.meta.get("depends_on")):
        target = board.cards.get(dependency)
        if target is None or target.meta.get("status") != "done":
            return False
    live = [claim for claim in read_claims(card) if claim_alive(claim, now)]
    if not live:
        return True
    if any(not read_front(claim) for claim in live):
        return False
    taken = {read_front(claim) for claim in live}
    try:
        return any(not front.done and front.id not in taken for front in card.fronts())
    except CardFormatError:
        return False


def describe_card(card_id: str, card: Card, reason: str) -> dict:
    return {
        "id": card_id,
        "title": str(card.meta.get("title", "")),
        "product": str(card.meta.get("product", "")),
        "status": str(card.meta.get("status", "")),
        "priority": read_priority(card),
        "reason": reason,
    }


def next_cards(board: Board, who: str, now: datetime, product: Optional[str] = None,
               tag: Optional[str] = None, limit: int = 10) -> list:
    check_now(now)
    candidates = []
    for card_id, card in board.cards.items():
        if product and card.meta.get("product") != product:
            continue
        if tag and tag not in to_list(card.meta.get("tags")):
            continue
        candidates.append((card_id, card))
    candidates.sort(key=lambda pair: rank_card(pair[1], now))
    mine, stalled, ready = [], [], []
    for card_id, card in candidates:
        claims = read_claims(card)
        own = [claim for claim in claims if str(claim.get("by", "")) == who and claim_alive(claim, now)]
        if own:
            until = min(read_moment(claim.get("until"), now) for claim in own)
            mine.append(describe_card(card_id, card, "seu claim até %s" % until.astimezone(now.tzinfo).strftime("%H:%M")))
        elif card.meta.get("status") == "doing" and claims and not any(claim_alive(c, now) for c in claims):
            stalled.append(describe_card(card_id, card, "claim vencido"))
        elif check_ready(board, card, now):
            ready.append(describe_card(card_id, card, "pronto, %s" % read_priority(card)))
    return (mine + stalled + ready)[:limit]


def drop_handoffs(card: Card) -> str:
    lines = card.body.split("\n")
    kept: list = []
    skipping = False
    for line in lines:
        if line.startswith("## "):
            skipping = line.rstrip() == "## Handoffs"
        if not skipping:
            kept.append(line)
    stripped = Card(card.path, card.meta, "\n".join(kept).rstrip("\n") + "\n")
    return stripped.to_text()


def read_handoff_moment(item) -> datetime:
    if item.at.tzinfo is None:
        return item.at.replace(tzinfo=timezone.utc)
    return item.at


def brief(board: Board, id: str, front: Optional[str] = None) -> dict:
    card = find_card(board, id)
    product = str(card.meta.get("product", ""))
    brief_path = board.root / "products" / product / "BRIEF.md"
    text = brief_path.read_text(encoding="utf-8") if brief_path.exists() else ""
    try:
        handoffs = card.handoffs()
    except CardFormatError as error:
        raise CommandError(str(error))
    latest: dict = {}
    for item in handoffs:
        latest[item.front] = item
    if front:
        chosen = [latest[front]] if front in latest else []
    else:
        chosen = sorted(latest.values(), key=read_handoff_moment)
    return {"brief": text, "card": drop_handoffs(card), "handoffs": [item.raw for item in chosen]}
