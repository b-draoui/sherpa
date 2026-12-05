from __future__ import annotations

from . import knowledge, playbooks as pb
from .llm import LLMClient
from .prompts import PLANNER_SYSTEM
from .recon import ReconResult
from .session import Session, Stage
from .utils import extract_json, slugify


class PlannerError(Exception):
    pass


def build_session(
    llm: LLMClient,
    *,
    room: str,
    recon: ReconResult,
    level: str,
    writeup: str | None = None,
    tasks: str | None = None,
) -> Session:
    relevant = pb.select(
        services=[s.name for s in recon.services],
        ports=[s.port for s in recon.services],
        text=recon.as_prompt_text(),
    )
    query = " ".join(s.describe() for s in recon.services) or recon.target
    grounding = knowledge.grounding_for(query)
    user = _planner_prompt(recon, level, writeup, relevant, grounding, tasks)
    raw = llm.complete("planner", PLANNER_SYSTEM, user,
                       temperature=0.2, max_tokens=6000, want_json=True)
    try:
        data = extract_json(raw)
    except ValueError as exc:
        raise PlannerError(
            f"The planner model did not return usable JSON. First 200 chars:\n"
            f"{raw[:200]}"
        ) from exc

    stages = _parse_stages(data)
    if not stages:
        raise PlannerError("The planner returned no stages. Try a fuller scan.")

    return Session(
        room=room,
        slug=slugify(room),
        target=recon.target,
        ip=recon.ip,
        level=level,
        summary=str(data.get("summary", "")).strip(),
        stages=stages,
        recon=recon.to_dict(),
        playbooks=[p.id for p in relevant],
    )


def _planner_prompt(recon: ReconResult, level: str, writeup: str | None,
                    relevant: list, grounding: str = "", tasks: str | None = None) -> str:
    parts = [
        f"Learner level: {level}.",
        "",
        "RECON OUTPUT:",
        recon.as_prompt_text(),
    ]
    if relevant:
        parts += [
            "",
            "TEACHING PLAYBOOKS that look relevant (align your stages and "
            "techniques with these named methods where they fit):",
        ]
        parts += [f"  - {p.id} ({p.domain}): {p.title}" for p in relevant]
    if writeup:
        clipped = writeup.strip()
        if len(clipped) > 12000:
            clipped = clipped[:12000] + "\n[...truncated...]"
        parts += [
            "",
            "WRITEUP (ground the path in this; it may omit exact flags):",
            clipped,
        ]
    if grounding:
        parts += [
            "",
            "RELATED WRITEUP EXCERPTS from the local knowledge base "
            "(already redacted — flags and credentials removed; use only as "
            "background, they may be from different boxes):",
            grounding,
        ]
    if tasks:
        clipped = tasks.strip()
        if len(clipped) > 6000:
            clipped = clipped[:6000] + "\n[...truncated...]"
        parts += [
            "",
            "ROOM TASK QUESTIONS (the intended learning path — use them as the "
            "skeleton for your stages, in order):",
            clipped,
        ]
    parts += ["", "Produce the solution map now, as JSON only."]
    return "\n".join(parts)


def _parse_stages(data: dict) -> list[Stage]:
    stages: list[Stage] = []
    for i, raw in enumerate(data.get("stages", [])):
        hints = [str(h).strip() for h in raw.get("hints", []) if str(h).strip()]
        while len(hints) < 4:
            hints.append(hints[-1] if hints else "Re-read the objective and "
                                                 "look at what recon told you.")
        stages.append(
            Stage(
                id=str(raw.get("id") or f"stage-{i + 1}"),
                objective=str(raw.get("objective", "")).strip(),
                tools=[str(t) for t in raw.get("tools", [])],
                technique=str(raw.get("technique", "")).strip(),
                hints=hints[:4],
                answer=str(raw.get("answer", "")).strip()
                or "No explicit answer was planned for this stage.",
            )
        )
    return stages
