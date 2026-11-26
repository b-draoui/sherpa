from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .config import STATE_DIR
from .utils import slugify

SESSIONS_DIR = STATE_DIR / "sessions"
ACTIVE_FILE = STATE_DIR / "active-room"


@dataclass
class Stage:
    id: str
    objective: str
    tools: list[str]
    technique: str
    hints: list[str]
    answer: str
    revealed: int = 0

    @property
    def ladder(self) -> list[str]:
        return [*self.hints, self.answer]

    @property
    def exhausted(self) -> bool:
        return self.revealed >= len(self.ladder)


@dataclass
class Session:
    room: str
    slug: str
    target: str
    ip: str
    level: str
    summary: str
    stages: list[Stage] = field(default_factory=list)
    recon: dict[str, Any] = field(default_factory=dict)
    playbooks: list[str] = field(default_factory=list)
    viewed_playbooks: list[str] = field(default_factory=list)


    @property
    def path(self) -> Path:
        return SESSIONS_DIR / f"{self.slug}.json"

    def save(self) -> None:
        SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
        data = {
            "room": self.room,
            "slug": self.slug,
            "target": self.target,
            "ip": self.ip,
            "level": self.level,
            "summary": self.summary,
            "recon": self.recon,
            "playbooks": self.playbooks,
            "viewed_playbooks": self.viewed_playbooks,
            "stages": [vars(s) for s in self.stages],
        }
        self.path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, slug: str) -> "Session":
        path = SESSIONS_DIR / f"{slug}.json"
        if not path.is_file():
            raise FileNotFoundError(f"No session for '{slug}'. Run `sherpa scan` first.")
        data = json.loads(path.read_text(encoding="utf-8"))
        stages = [Stage(**s) for s in data.get("stages", [])]
        return cls(
            room=data["room"], slug=data["slug"], target=data["target"],
            ip=data["ip"], level=data["level"], summary=data.get("summary", ""),
            stages=stages, recon=data.get("recon", {}),
            playbooks=data.get("playbooks", []),
            viewed_playbooks=data.get("viewed_playbooks", []),
        )


    def current_stage(self) -> Stage | None:
        for stage in self.stages:
            if not stage.exhausted:
                return stage
        return self.stages[-1] if self.stages else None

    def stage_by_id(self, stage_id: str) -> Stage | None:
        return next((s for s in self.stages if s.id == stage_id), None)


def set_active(slug: str) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    ACTIVE_FILE.write_text(slug, encoding="utf-8")


def get_active() -> str | None:
    if ACTIVE_FILE.is_file():
        return ACTIVE_FILE.read_text(encoding="utf-8").strip() or None
    return None


def resolve_slug(room: str | None) -> str:
    if room:
        return slugify(room)
    active = get_active()
    if not active:
        raise FileNotFoundError(
            "No active room. Start one with `sherpa scan <target> --room <name>`, "
            "or pass --room to say which session you mean."
        )
    return active


def list_sessions() -> list[str]:
    if not SESSIONS_DIR.is_dir():
        return []
    return sorted(p.stem for p in SESSIONS_DIR.glob("*.json"))
