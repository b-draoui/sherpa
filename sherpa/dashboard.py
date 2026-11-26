from __future__ import annotations

import html
from dataclasses import dataclass

from . import playbooks as pb
from .session import Session, list_sessions


@dataclass
class DomainStat:
    domain: str
    total: int
    referenced: int
    practiced: int

    @property
    def status(self) -> str:
        if self.practiced:
            return "practiced"
        if self.referenced:
            return "seen"
        return "locked"


def _collect() -> tuple[list[Session], list[DomainStat], dict]:
    sessions = []
    for slug in list_sessions():
        try:
            sessions.append(Session.load(slug))
        except Exception:
            continue

    referenced: set[str] = set()
    practiced: set[str] = set()
    for s in sessions:
        referenced.update(s.playbooks)
        practiced.update(s.viewed_playbooks)

    by_domain: dict[str, list] = {}
    for book in pb.load_all():
        by_domain.setdefault(book.domain, []).append(book)

    stats = []
    for domain, books in sorted(by_domain.items()):
        ids = {b.id for b in books}
        stats.append(DomainStat(
            domain=domain,
            total=len(books),
            referenced=len(ids & referenced),
            practiced=len(ids & practiced),
        ))

    totals = {
        "rooms": len(sessions),
        "stages": sum(len(s.stages) for s in sessions),
        "solved": sum(1 for s in sessions for st in s.stages if st.exhausted),
        "read": len(practiced),
        "playbooks": len(pb.load_all()),
    }
    return sessions, stats, totals


def render_html(sessions: list[Session], stats: list[DomainStat], totals: dict) -> str:
    def esc(x: object) -> str:
        return html.escape(str(x))

    room_cards = []
    for s in sessions:
        bars = []
        for st in s.stages:
            pct = int(100 * st.revealed / max(len(st.ladder), 1))
            done = "done" if st.exhausted else ""
            bars.append(
                f'<div class="stage"><span class="obj">{esc(st.objective)}</span>'
                f'<div class="bar"><i class="{done}" style="width:{pct}%"></i></div></div>'
            )
        solved = sum(1 for st in s.stages if st.exhausted)
        room_cards.append(
            f'<div class="card"><h3>{esc(s.room)} '
            f'<small>{esc(s.ip)} · {solved}/{len(s.stages)} solved</small></h3>'
            f'<p class="muted">{esc(s.summary)}</p>{"".join(bars)}</div>'
        )
    rooms_html = "".join(room_cards) or '<p class="muted">No rooms yet. Run <code>sherpa scan</code>.</p>'

    tiles = []
    for d in stats:
        label = {"practiced": "practiced", "seen": "seen", "locked": "not started"}[d.status]
        tiles.append(
            f'<div class="tile {d.status}"><b>{esc(d.domain)}</b>'
            f'<span>{d.practiced}/{d.total} read</span>'
            f'<em>{label}</em></div>'
        )
    tree_html = "".join(tiles)

    return _TEMPLATE.format(
        rooms=totals["rooms"], solved=totals["solved"], stages=totals["stages"],
        read=totals["read"], playbooks=totals["playbooks"],
        room_cards=rooms_html, skill_tree=tree_html,
    )


def build() -> str:
    sessions, stats, totals = _collect()
    return render_html(sessions, stats, totals)


_TEMPLATE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sherpa — progress</title>
<style>
  :root {{ --bg:#0f1117; --card:#171a22; --line:#262b36; --fg:#e6e8ee;
           --muted:#8b93a3; --accent:#4f8cff; --done:#38c172; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--fg);
          font:15px/1.5 -apple-system,Segoe UI,Roboto,sans-serif; }}
  header {{ padding:28px 32px; border-bottom:1px solid var(--line); }}
  header h1 {{ margin:0; font-size:22px; }}
  header p {{ margin:4px 0 0; color:var(--muted); }}
  .stats {{ display:flex; gap:14px; flex-wrap:wrap; padding:20px 32px; }}
  .stat {{ background:var(--card); border:1px solid var(--line); border-radius:10px;
           padding:14px 18px; min-width:110px; }}
  .stat b {{ display:block; font-size:24px; }}
  .stat span {{ color:var(--muted); font-size:13px; }}
  main {{ padding:8px 32px 40px; }}
  h2 {{ font-size:14px; text-transform:uppercase; letter-spacing:.06em;
        color:var(--muted); margin:28px 0 12px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(260px,1fr)); gap:14px; }}
  .card {{ background:var(--card); border:1px solid var(--line); border-radius:12px; padding:16px; }}
  .card h3 {{ margin:0 0 6px; font-size:16px; }}
  .card small {{ color:var(--muted); font-weight:400; font-size:12px; }}
  .muted {{ color:var(--muted); font-size:13px; }}
  .stage {{ margin:8px 0; }}
  .stage .obj {{ font-size:13px; }}
  .bar {{ height:7px; background:var(--line); border-radius:4px; margin-top:3px; overflow:hidden; }}
  .bar i {{ display:block; height:100%; background:var(--accent); }}
  .bar i.done {{ background:var(--done); }}
  .tree {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(150px,1fr)); gap:12px; }}
  .tile {{ background:var(--card); border:1px solid var(--line); border-radius:12px;
           padding:14px; display:flex; flex-direction:column; gap:3px; }}
  .tile b {{ text-transform:capitalize; }}
  .tile span {{ color:var(--muted); font-size:12px; }}
  .tile em {{ font-style:normal; font-size:11px; text-transform:uppercase; letter-spacing:.05em; }}
  .tile.practiced {{ border-color:var(--done); }}
  .tile.practiced em {{ color:var(--done); }}
  .tile.seen em {{ color:var(--accent); }}
  .tile.locked {{ opacity:.55; }}
  .tile.locked em {{ color:var(--muted); }}
</style></head><body>
<header><h1>Sherpa</h1><p>Your climb so far — holds you've made, not ones made for you.</p></header>
<div class="stats">
  <div class="stat"><b>{rooms}</b><span>rooms</span></div>
  <div class="stat"><b>{solved}</b><span>stages solved</span></div>
  <div class="stat"><b>{stages}</b><span>stages total</span></div>
  <div class="stat"><b>{read}</b><span>playbooks read</span></div>
  <div class="stat"><b>{playbooks}</b><span>playbooks available</span></div>
</div>
<main>
  <h2>Rooms</h2>
  <div class="grid">{room_cards}</div>
  <h2>Skill tree</h2>
  <div class="tree">{skill_tree}</div>
</main>
</body></html>"""
