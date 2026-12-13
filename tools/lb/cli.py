from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

from . import commands
from .board import Board
from .card import parse_timestamp
from .commands import CommandError
from .gitops import GitError, run_write
from .validate import validate_against_ref, validate_board

ROOT = Path(__file__).resolve().parents[2]


class UsageError(Exception):
    pass


def parse_args(argv: list) -> dict:
    values = {}
    for item in argv:
        if "=" not in item:
            raise UsageError("argumento sem '=': %s" % item)
        key, value = item.split("=", 1)
        values[key] = value
    return values


def read_now(values: dict) -> datetime:
    if values.get("NOW"):
        return parse_timestamp(values["NOW"])
    return datetime.now().astimezone()


def require(values: dict, *keys: str) -> None:
    missing = [key for key in keys if not values.get(key)]
    if missing:
        raise UsageError("faltam: %s" % ", ".join(missing))


def resolve_who(board: Board, values: dict) -> str:
    if values.get("WHO"):
        return values["WHO"]
    result = subprocess.run(["git", "config", "user.email"], cwd=board.root, capture_output=True, text=True)
    email = result.stdout.strip()
    for login, person in board.people.items():
        if email and person.email == email:
            return login
    raise UsageError("WHO não identificado: passe WHO=<login> ou cadastre-se em products.yml")


def read_session(values: dict) -> str:
    return values.get("SESSION") or os.environ.get("CLAUDE_SESSION_ID") or "manual"


def write_with_git(root: Path, message: str, change) -> None:
    def mutate(board: Board):
        return message, change(board)
    commit = run_write(root, mutate)
    print("%s (%s)" % (message, commit[:7]))


def run_next(root: Path, values: dict) -> int:
    board = Board.load(root)
    who = resolve_who(board, values)
    cards = commands.next_cards(board, who, read_now(values), product=values.get("P") or None,
                                tag=values.get("TAG") or None)
    if values.get("JSON"):
        print(json.dumps(cards, ensure_ascii=False, indent=2))
        return 0
    for item in cards:
        print("%-12s %-3s %-8s %s — %s" % (item["id"], item["priority"], item["status"], item["title"], item["reason"]))
    if not cards:
        print("nada para pegar agora")
    return 0


def run_new(root: Path, values: dict) -> int:
    require(values, "P", "T")
    now = read_now(values)
    created = {}

    def mutate(board: Board):
        card_id, paths = commands.new_card(board, values["P"], values["T"], type=values.get("TYPE") or "feature",
                                           status=values.get("S") or "backlog", who=resolve_who(board, values), now=now)
        created["id"] = card_id
        return "Create %s" % card_id, paths

    commit = run_write(root, mutate)
    print("Create %s (%s)" % (created["id"], commit[:7]))
    return 0


def run_take(root: Path, values: dict) -> int:
    require(values, "ID")
    now = read_now(values)
    front = values.get("F") or None
    hours = int(values.get("H") or commands.CLAIM_HOURS)
    message = "Take %s%s" % (values["ID"], " " + front if front else "")
    write_with_git(root, message, lambda board: commands.take(
        board, values["ID"], resolve_who(board, values), read_session(values), front=front, hours=hours, now=now))
    return 0


def run_release(root: Path, values: dict) -> int:
    require(values, "ID")
    now = read_now(values)
    front = values.get("F") or None
    message = "Release %s%s" % (values["ID"], " " + front if front else "")
    write_with_git(root, message, lambda board: commands.release(
        board, values["ID"], resolve_who(board, values), front=front, now=now))
    return 0


def run_move(root: Path, values: dict) -> int:
    require(values, "ID", "S")
    now = read_now(values)
    write_with_git(root, "Move %s to %s" % (values["ID"], values["S"]), lambda board: commands.move(
        board, values["ID"], values["S"], resolve_who(board, values), now=now, evidence=values.get("EV") or None,
        blocked_by=values.get("B") or None, reason=values.get("R") or None))
    return 0


def run_handoff(root: Path, values: dict) -> int:
    require(values, "ID", "BODY")
    body = Path(values["BODY"]).read_text(encoding="utf-8")
    now = read_now(values)
    write_with_git(root, "Hand off %s" % values["ID"], lambda board: commands.handoff(
        board, values["ID"], resolve_who(board, values), read_session(values), body, now=now))
    return 0


def run_brief(root: Path, values: dict) -> int:
    require(values, "ID")
    print(json.dumps(commands.brief(Board.load(root), values["ID"], front=values.get("F") or None),
                     ensure_ascii=False, indent=2))
    return 0


def run_check(root: Path, values: dict) -> int:
    board = Board.load(root)
    issues = validate_board(board, read_now(values))
    if values.get("BASE"):
        try:
            issues += validate_against_ref(board, root, values["BASE"])
        except (subprocess.CalledProcessError, GitError) as error:
            print("error - BASE: não foi possível comparar com %s: %s" % (values["BASE"], getattr(error, "stderr", error)))
            return 1
    for issue in issues:
        print("%s %s %s: %s" % (issue.level, issue.card_id, issue.field, issue.message))
    errors = [issue for issue in issues if issue.level == "error"]
    if not issues:
        print("ok")
    return 1 if errors else 0


def run_board(root: Path, values: dict) -> int:
    from .site import build_site
    out = root / (values.get("OUT") or "_site")
    build_site(Board.load(root), out, os.environ.get("GITHUB_REPOSITORY") or "orla-bank/logbook", read_now(values))
    print(out / "index.html")
    return 0


COMMANDS = {
    "next": run_next,
    "new": run_new,
    "take": run_take,
    "release": run_release,
    "move": run_move,
    "handoff": run_handoff,
    "brief": run_brief,
    "check": run_check,
    "board": run_board,
}


def main(argv: list, root: Optional[Path] = None) -> int:
    root = Path(root or os.environ.get("LOGBOOK_ROOT") or ROOT)
    if not argv or argv[0] not in COMMANDS:
        print("uso: logbook.py {%s} K=V ..." % ",".join(COMMANDS), file=sys.stderr)
        return 2
    try:
        return COMMANDS[argv[0]](root, parse_args(argv[1:]))
    except UsageError as error:
        print(error, file=sys.stderr)
        return 2
    except (CommandError, GitError) as error:
        print(error, file=sys.stderr)
        return 1
