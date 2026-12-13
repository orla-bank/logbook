from __future__ import annotations

import html
from datetime import datetime
from pathlib import Path

from .board import Board
from .card import Card
from .validate import STATUSES, claim_alive, to_list

LABELS = {
    "backlog": "Backlog", "ready": "Pronto", "doing": "Fazendo", "review": "Revisão",
    "blocked": "Bloqueado", "done": "Feito", "cancelled": "Cancelado",
}

STYLE = """
body{font:14px/1.4 system-ui,sans-serif;margin:0;background:#f6f7f9;color:#1d2430}
header{padding:12px 16px;background:#0b3d5c;color:#fff;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
header h1{font-size:18px;margin:0 12px 0 0}
select{padding:4px}
main{display:flex;gap:10px;padding:12px;overflow-x:auto;align-items:flex-start}
section{min-width:230px;flex:1;background:#e9ecf1;border-radius:6px;padding:8px}
section h2{font-size:13px;margin:0 0 8px;text-transform:uppercase;color:#4a5568}
article{background:#fff;border-radius:5px;padding:8px;margin-bottom:8px;box-shadow:0 1px 2px #0002}
article .id{font-weight:600;font-size:12px;color:#0b3d5c}
article .title{margin:4px 0}
article .meta{font-size:12px;color:#5a6575}
article .stale{color:#b42318;font-weight:600}
article a{font-size:12px;margin-right:8px}
.tag{display:inline-block;background:#eef2f7;border-radius:3px;padding:0 4px;margin-right:3px;font-size:11px}
"""

SCRIPT = """
function applyFilters(){
  var p=document.getElementById('product').value,t=document.getElementById('tag').value;
  document.querySelectorAll('article').forEach(function(a){
    var ok=(!p||a.dataset.product===p)&&(!t||(' '+a.dataset.tags+' ').indexOf(' '+t+' ')>=0);
    a.style.display=ok?'':'none';
  });
}
"""


def escape_text(value) -> str:
    return html.escape(str(value or ""), quote=True)


def describe_claims(card: Card, now: datetime) -> str:
    claims = to_list(card.meta.get("claims"))
    if not claims:
        return ""
    alive = [claim for claim in claims if claim_alive(claim, now)]
    if not alive:
        return '<div class="meta stale">parado: claim vencido</div>'
    parts = []
    for claim in alive:
        front = " (%s)" % claim.get("front") if claim.get("front") else ""
        parts.append("%s%s até %s" % (claim.get("by"), front, str(claim.get("until", ""))[11:16]))
    return '<div class="meta">%s</div>' % escape_text(", ".join(parts))


def describe_dependencies(board: Board, card: Card) -> str:
    open_ids = []
    for dep in to_list(card.meta.get("depends_on")):
        other = board.cards.get(dep)
        if other is None or other.meta.get("status") != "done":
            open_ids.append(dep)
    if not open_ids:
        return ""
    return '<div class="meta">espera: %s</div>' % escape_text(", ".join(open_ids))


def describe_fronts(card: Card) -> str:
    try:
        fronts = card.fronts()
    except Exception:
        return ""
    if not fronts:
        return ""
    done = len([front for front in fronts if front.done])
    return '<div class="meta">frentes %d/%d</div>' % (done, len(fronts))


def render_card(board: Board, card_id: str, card: Card, repo: str, now: datetime) -> str:
    relative = card.path.relative_to(board.root).as_posix()
    tags = to_list(card.meta.get("tags"))
    tag_html = "".join('<span class="tag">%s</span>' % escape_text(tag) for tag in tags)
    return (
        '<article data-product="%s" data-tags="%s">'
        '<div class="id">%s · %s</div><div class="title">%s</div>%s%s%s%s'
        '<a href="https://github.com/%s/blob/main/%s">ver</a>'
        '<a href="https://github.com/%s/edit/main/%s">editar no GitHub</a>'
        "</article>"
    ) % (
        escape_text(card.meta.get("product")), escape_text(" ".join(tags)),
        escape_text(card_id), escape_text(card.meta.get("priority") or "p2"), escape_text(card.meta.get("title")),
        '<div class="meta">%s</div>' % tag_html if tag_html else "",
        describe_claims(card, now), describe_dependencies(board, card), describe_fronts(card),
        escape_text(repo), escape_text(relative), escape_text(repo), escape_text(relative),
    )


def rank_card(item: tuple) -> tuple:
    card_id, card = item
    return (str(card.meta.get("priority") or "p2"), str(card.meta.get("created") or ""), card_id)


def build_index(board: Board, repo: str, now: datetime) -> str:
    columns = []
    for status in STATUSES:
        cards = sorted([(cid, c) for cid, c in board.cards.items() if c.meta.get("status") == status], key=rank_card)
        body = "".join(render_card(board, cid, c, repo, now) for cid, c in cards)
        columns.append("<section><h2>%s (%d)</h2>%s</section>" % (LABELS[status], len(cards), body))
    products = "".join('<option value="%s">%s</option>' % (escape_text(slug), escape_text(product.title))
                       for slug, product in sorted(board.products.items()))
    tags = sorted({tag for card in board.cards.values() for tag in to_list(card.meta.get("tags"))})
    tag_options = "".join('<option value="%s">%s</option>' % (escape_text(tag), escape_text(tag)) for tag in tags)
    return (
        '<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1"><title>Logbook da Orla</title>'
        "<style>%s</style></head><body><header><h1>Logbook da Orla</h1>"
        '<select id="product" onchange="applyFilters()"><option value="">todos os produtos</option>%s</select>'
        '<select id="tag" onchange="applyFilters()"><option value="">todas as tags</option>%s</select>'
        '<span>gerado em %s</span></header><main>%s</main><script>%s</script></body></html>\n'
    ) % (STYLE, products, tag_options, escape_text(now.isoformat(timespec="minutes")), "".join(columns), SCRIPT)


def build_site(board: Board, out: Path, repo: str, now: datetime) -> None:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(build_index(board, repo, now), encoding="utf-8")
