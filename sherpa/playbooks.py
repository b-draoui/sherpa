from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import yaml


@dataclass
class Playbook:
    id: str
    domain: str
    title: str
    body: str
    services: list[str] = field(default_factory=list)
    ports: list[int] = field(default_factory=list)
    keywords: list[str] = field(default_factory=list)
    tools: list[str] = field(default_factory=list)
    path: Path | None = None

    def matches(self, *, services: list[str], ports: list[int], text: str) -> int:
        score = 0
        svc = {s.lower() for s in services}
        for s in self.services:
            if s.lower() in svc or any(s.lower() in x for x in svc):
                score += 3
        score += 3 * len(set(self.ports) & set(ports))
        low = text.lower()
        for kw in self.keywords:
            if kw.lower() in low:
                score += 1
        return score


def playbooks_dir() -> Path:
    override = os.environ.get("SHERPA_PLAYBOOKS")
    if override:
        return Path(override).expanduser()
    return Path(__file__).resolve().parent.parent / "playbooks"


_FRONTMATTER = re.compile(r"^---\s*\n(.*?)\n---\s*\n(.*)$", re.DOTALL)


def _parse(path: Path) -> Playbook | None:
    text = path.read_text(encoding="utf-8")
    m = _FRONTMATTER.match(text)
    if not m:
        return None
    try:
        meta = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        return None
    body = m.group(2).strip()
    trig = meta.get("triggers", {}) or {}
    return Playbook(
        id=str(meta.get("id") or path.stem),
        domain=str(meta.get("domain", "general")),
        title=str(meta.get("title", path.stem)),
        body=body,
        services=[str(s) for s in trig.get("services", [])],
        ports=[int(p) for p in trig.get("ports", [])],
        keywords=[str(k) for k in trig.get("keywords", [])],
        tools=[str(t) for t in meta.get("tools", [])],
        path=path,
    )


@lru_cache(maxsize=1)
def load_all() -> tuple[Playbook, ...]:
    directory = playbooks_dir()
    if not directory.is_dir():
        return ()
    out = []
    for path in sorted(directory.glob("*.md")):
        pb = _parse(path)
        if pb is not None:
            out.append(pb)
    return tuple(out)


def get(playbook_id: str) -> Playbook | None:
    return next((p for p in load_all() if p.id == playbook_id), None)


def domains() -> list[str]:
    return sorted({p.domain for p in load_all()})


def select(services: list[str], ports: list[int], text: str, *, limit: int = 4) -> list[Playbook]:
    scored = [(pb.matches(services=services, ports=ports, text=text), pb)
              for pb in load_all()]
    hits = [pb for score, pb in sorted(scored, key=lambda x: x[0], reverse=True) if score > 0]
    return hits[:limit]
