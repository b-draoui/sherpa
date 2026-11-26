from __future__ import annotations

import json
import sys
from typing import Any, Callable

from . import __version__, playbooks as pb
from .coach import give_hint
from .config import load_config
from .knowledge import DB_PATH, Knowledge
from .llm import LLMClient
from .planner import build_session
from .recon import run_recon
from .scope import check_target
from .session import Session, resolve_slug, set_active

PROTOCOL_VERSION = "2024-11-05"


def _tool_scan(args: dict[str, Any]) -> str:
    cfg = load_config()
    target = args["target"]
    scope = check_target(target, cfg.scope_allow, cfg.scope_allow_public)
    if not scope.allowed:
        return f"Refused: {scope.reason}"
    recon = run_recon(scope, fast=args.get("fast", True))
    session = build_session(
        LLMClient(cfg), room=args.get("room") or scope.host,
        recon=recon, level=args.get("level") or cfg.level,
    )
    session.save()
    set_active(session.slug)
    lines = [f"Scanned {session.room} ({session.ip}). {session.summary}",
             f"{len(session.stages)} stages mapped. Ask for a hint with sherpa_hint.",
             "Stages: " + ", ".join(s.objective for s in session.stages)]
    return "\n".join(lines)


def _tool_hint(args: dict[str, Any]) -> str:
    cfg = load_config()
    session = Session.load(resolve_slug(args.get("room")))
    hint = give_hint(session, LLMClient(cfg), message=args.get("message", ""),
                     stage_id=args.get("stage"))
    out = [f"[{session.room}] rung {hint.rung}/5 ({hint.label}) — {hint.stage_objective}",
           hint.text]
    if hint.playbook_id:
        out.append(f"Method playbook: {hint.playbook_id}")
    out.append("Relay this nudge to the learner. Do not solve the step for them "
               "or reveal a deeper rung; call sherpa_hint again if they stay stuck.")
    return "\n".join(out)


def _tool_status(args: dict[str, Any]) -> str:
    session = Session.load(resolve_slug(args.get("room")))
    rows = [f"{session.room} ({session.ip}) — {session.summary}"]
    for i, st in enumerate(session.stages, 1):
        dots = "#" * st.revealed + "-" * (len(st.ladder) - st.revealed)
        rows.append(f"  {i}. {st.objective} [{dots}]")
    return "\n".join(rows)


def _tool_playbook(args: dict[str, Any]) -> str:
    book = pb.get(args["id"])
    if book is None:
        listing = ", ".join(b.id for b in pb.load_all())
        return f"No playbook '{args['id']}'. Available: {listing}"
    return f"# {book.title}\n\n{book.body}"


def _tool_search(args: dict[str, Any]) -> str:
    if not DB_PATH.is_file():
        return "Knowledge base is empty. Ingest writeups with the CLI first."
    kb = Knowledge()
    try:
        hits = kb.search(args["query"], k=args.get("k", 4))
    finally:
        kb.close()
    if not hits:
        return "No matches."
    return "\n\n".join(f"[{h.source}] {h.text}" for h in hits)


TOOLS: dict[str, dict[str, Any]] = {
    "sherpa_scan": {
        "description": "Recon an authorised lab box and build its hint ladder. "
                       "Only touches in-scope lab ranges.",
        "schema": {
            "type": "object",
            "properties": {
                "target": {"type": "string", "description": "IP or host of the lab box"},
                "room": {"type": "string"},
                "level": {"type": "string", "enum": ["beginner", "intermediate", "advanced"]},
                "fast": {"type": "boolean", "description": "top-1000 ports only"},
            },
            "required": ["target"],
        },
        "handler": _tool_scan,
    },
    "sherpa_hint": {
        "description": "Get the next graded hint for a stuck learner. Returns a "
                       "nudge, not the answer; call again to go one rung deeper.",
        "schema": {
            "type": "object",
            "properties": {
                "room": {"type": "string"},
                "message": {"type": "string", "description": "what the learner is stuck on"},
                "stage": {"type": "string"},
            },
        },
        "handler": _tool_hint,
    },
    "sherpa_status": {
        "description": "Show how far each stage of a room is revealed.",
        "schema": {"type": "object", "properties": {"room": {"type": "string"}}},
        "handler": _tool_status,
    },
    "sherpa_playbook": {
        "description": "Read a teaching playbook explaining how to learn a technique.",
        "schema": {
            "type": "object",
            "properties": {"id": {"type": "string"}},
            "required": ["id"],
        },
        "handler": _tool_playbook,
    },
    "sherpa_search": {
        "description": "Search the local, redacted writeup knowledge base.",
        "schema": {
            "type": "object",
            "properties": {"query": {"type": "string"}, "k": {"type": "integer"}},
            "required": ["query"],
        },
        "handler": _tool_search,
    },
}


def _result(req_id: Any, result: dict[str, Any]) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _error(req_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def handle_request(req: dict[str, Any]) -> dict[str, Any] | None:
    method = req.get("method")
    req_id = req.get("id")

    if method == "initialize":
        return _result(req_id, {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "sherpa", "version": __version__},
        })
    if method == "notifications/initialized":
        return None
    if method == "ping":
        return _result(req_id, {})
    if method == "tools/list":
        return _result(req_id, {"tools": [
            {"name": name, "description": spec["description"], "inputSchema": spec["schema"]}
            for name, spec in TOOLS.items()
        ]})
    if method == "tools/call":
        params = req.get("params", {})
        name = params.get("name")
        spec = TOOLS.get(name)
        if spec is None:
            return _error(req_id, -32602, f"Unknown tool: {name}")
        try:
            text = spec["handler"](params.get("arguments", {}) or {})
            return _result(req_id, {"content": [{"type": "text", "text": text}]})
        except Exception as exc:
            return _result(req_id, {
                "content": [{"type": "text", "text": f"Error: {exc}"}],
                "isError": True,
            })
    if req_id is not None:
        return _error(req_id, -32601, f"Method not found: {method}")
    return None


def serve(stdin=None, stdout=None) -> None:
    stdin = stdin or sys.stdin
    stdout = stdout or sys.stdout
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle_request(req)
        if resp is not None:
            stdout.write(json.dumps(resp) + "\n")
            stdout.flush()
