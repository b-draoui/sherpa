from __future__ import annotations

from dataclasses import dataclass

from . import playbooks as pb
from .config import ConfigError
from .llm import LLMClient, LLMError
from .prompts import COACH_SYSTEM
from .session import Session, Stage

RUNG_LABELS = ["nudge", "tool / zone", "technique", "near-exact", "answer"]

_TRIVIAL = {"", "hint", "next", "stuck", "help", "indice", "bloqué", "bloque",
            "coince", "coincé", "more", "encore"}


@dataclass
class Hint:
    stage_id: str
    stage_objective: str
    rung: int
    label: str
    text: str
    exhausted: bool
    used_llm: bool
    playbook_id: str = ""
    playbook_title: str = ""


def give_hint(
    session: Session,
    llm: LLMClient | None,
    *,
    message: str = "",
    stage_id: str | None = None,
    look_context: str | None = None,
) -> Hint:
    stage = _pick_stage(session, stage_id)
    if stage is None:
        if stage_id:
            raise ValueError(
                f"No stage '{stage_id}' in this session. "
                f"Run `sherpa status` to see the stage ids."
            )
        raise ValueError("This session has no stages.")

    if stage.exhausted:
        return Hint(stage.id, stage.objective, len(stage.ladder),
                    RUNG_LABELS[-1], stage.answer, True, False)

    rung_index = stage.revealed
    rung_text = stage.ladder[rung_index]
    stage.revealed += 1
    session.save()

    specific = message.strip().lower() not in _TRIVIAL
    used_llm = False
    text = rung_text

    if specific and llm is not None:
        try:
            text = _reword(llm, stage, rung_index, rung_text, message, look_context)
            used_llm = True
        except (LLMError, ConfigError):
            # No key or every model busy: the stored rung is still a good hint.
            text = rung_text

    book = _playbook_for(stage)
    return Hint(
        stage_id=stage.id,
        stage_objective=stage.objective,
        rung=rung_index + 1,
        label=RUNG_LABELS[min(rung_index, len(RUNG_LABELS) - 1)],
        text=text,
        exhausted=stage.exhausted,
        used_llm=used_llm,
        playbook_id=book.id if book else "",
        playbook_title=book.title if book else "",
    )


def _playbook_for(stage: Stage):
    text = " ".join([stage.objective, stage.technique, " ".join(stage.tools)])
    hits = pb.select(services=[], ports=[], text=text, limit=1)
    return hits[0] if hits else None


def _pick_stage(session: Session, stage_id: str | None) -> Stage | None:
    if stage_id:
        return session.stage_by_id(stage_id)
    return session.current_stage()


def _reword(
    llm: LLMClient,
    stage: Stage,
    rung_index: int,
    rung_text: str,
    message: str,
    look_context: str | None,
) -> str:
    parts = [
        f"Current stage objective: {stage.objective}",
        f"Rung to deliver (number {rung_index + 1} of 5, "
        f"'{RUNG_LABELS[min(rung_index, 4)]}'): {rung_text}",
        "",
        f"Learner's message: {message}",
    ]
    if look_context:
        parts += ["", "What the learner has recently run (terminal tail):",
                  look_context[-2000:]]
    parts.append("\nReply with the hint for this rung only. Do not go deeper.")
    return llm.complete("coach", COACH_SYSTEM, "\n".join(parts),
                        temperature=0.3, max_tokens=800).strip()
