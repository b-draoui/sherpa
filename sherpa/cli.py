from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

import requests
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from . import __version__
from .capture import CaptureError, read_tail, start_capture, stop_capture
from .coach import give_hint
from .config import STATE_DIR, Config, ConfigError, load_config
from .llm import LLMClient, load_usage
from .planner import PlannerError, build_session
from .recon import run_recon
from .scope import ScopeError, check_target
from .session import (
    Session, list_sessions, resolve_slug, set_active,
)

console = Console()
err = Console(stderr=True)

BANNER = (
    "Sherpa points at authorised practice labs only "
    "(TryHackMe, HackTheBox, PortSwigger, a range you own). "
    "You are responsible for having permission to test any target."
)


def _load(args) -> Config:
    try:
        return load_config(getattr(args, "config", None))
    except ConfigError as exc:
        err.print(f"[red]Config error:[/red] {exc}")
        sys.exit(2)


def _fail(msg: str, code: int = 1) -> None:
    err.print(f"[red]error:[/red] {msg}")
    sys.exit(code)


def _load_writeup(ref: str | None) -> str | None:
    if not ref:
        return None
    if ref.startswith(("http://", "https://")):
        try:
            resp = requests.get(ref, timeout=20)
            resp.raise_for_status()
            return resp.text
        except requests.RequestException as exc:
            _fail(f"Could not fetch writeup {ref}: {exc}")
    path = Path(ref).expanduser()
    if not path.is_file():
        _fail(f"Writeup file not found: {path}")
    return path.read_text(encoding="utf-8", errors="replace")


def cmd_init(args) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    (STATE_DIR / "sessions").mkdir(exist_ok=True)
    console.print(f"[green]State directory ready:[/green] {STATE_DIR}")

    target = STATE_DIR / "sherpa.yaml"
    example = Path(__file__).resolve().parent.parent / "sherpa.yaml.example"
    if target.is_file():
        console.print(f"Config already exists at {target}")
    elif example.is_file():
        shutil.copy(example, target)
        console.print(f"[green]Wrote a starter config:[/green] {target}")

    table = Table(title="Toolbox check", show_header=True, header_style="bold")
    table.add_column("tool")
    table.add_column("status")
    for tool, why in [("nmap", "service detection"), ("tmux", "terminal capture")]:
        ok = shutil.which(tool) is not None
        mark = "[green]found[/green]" if ok else "[yellow]missing[/yellow]"
        table.add_row(tool, f"{mark}  ({why})")
    console.print(table)

    console.print(Panel.fit(
        "Set free provider keys in a .env file before scanning:\n"
        "  1. NVIDIA_API_KEY      https://build.nvidia.com  (main: GLM-5.3, DeepSeek V4)\n"
        "  2. OPENROUTER_API_KEY  https://openrouter.ai/keys  (backup)\n"
        "  3. optional extra backups: GEMINI_API_KEY, GROQ_API_KEY\n"
        "Then:  sherpa providers",
        title="Next step", border_style="cyan"))


def cmd_providers(args) -> None:
    cfg = _load(args)
    llm = LLMClient(cfg)
    table = Table(title="Providers", header_style="bold")
    table.add_column("provider")
    table.add_column("reachable")
    table.add_column("detail")
    for name in sorted(cfg.providers):
        ok, detail = llm.ping(name)
        mark = "[green]yes[/green]" if ok else "[red]no[/red]"
        table.add_row(name, mark, detail if not ok else "")
    console.print(table)
    catalogs: dict[str, set[str] | None] = {}

    def tag(p) -> str:
        if not cfg.has_key(p.provider):
            return " [dim](no key, skipped)[/dim]"
        if p.provider not in catalogs:
            catalogs[p.provider] = llm.list_models(p.provider)
        ids = catalogs[p.provider]
        if ids and p.model not in ids:
            return " [yellow](not served any more? fix it in sherpa.yaml)[/yellow]"
        return ""

    for role, prof in cfg.profiles.items():
        console.print(f"[bold]{role}[/bold] tries, in order:")
        for i, p in enumerate(prof.chain(), 1):
            console.print(f"  {i}. {p.provider}:{p.model}{tag(p)}")
    usage = load_usage()
    if usage:
        used = ", ".join(f"{k}={v}" for k, v in sorted(usage.items()))
        console.print(f"[dim]Model calls today:[/dim] {used}")


def cmd_scan(args) -> None:
    cfg = _load(args)
    console.print(Panel.fit(BANNER, border_style="yellow", title="scope"))

    target = args.target
    room_override = args.room
    if args.htb:
        import os

        from .platforms import PlatformError, htb_active_machine
        try:
            machine = htb_active_machine(os.environ.get("HTB_TOKEN", ""))
        except PlatformError as exc:
            _fail(str(exc))
        target = machine.ip
        room_override = room_override or machine.name
        console.print(f"[green]HackTheBox:[/green] active machine "
                      f"{machine.name} at {machine.ip}")
    if not target:
        _fail("No target. Give an IP/host, or use --htb with a spawned machine.")

    try:
        scope = check_target(target, cfg.scope_allow, cfg.scope_allow_public)
    except ScopeError as exc:
        _fail(str(exc))

    console.print(f"Target [bold]{scope.host}[/bold] -> {scope.ip}")
    if not scope.allowed:
        _fail(scope.reason + "\nRefusing to scan an out-of-scope target.")
    console.print(f"[green]In scope:[/green] {scope.reason}")
    if not scope.is_private and not args.yes:
        console.print("[yellow]This is a public address.[/yellow] "
                      "Re-run with --yes to confirm you are authorised.")
        sys.exit(1)

    level = args.level or cfg.level
    room = room_override or scope.host

    with console.status("Running recon (this can take a while on a full scan)..."):
        recon = run_recon(scope, fast=args.fast)
    console.print(f"[green]Recon done:[/green] {len(recon.services)} open service(s).")
    if args.show_recon:
        console.print(recon.as_prompt_text())
    for note in recon.errors:
        console.print(f"[dim]note:[/dim] {note}")

    writeup = _load_writeup(args.writeup)
    if not writeup and args.find_writeup:
        from .writeups import WriteupError, auto_writeup
        name = args.name or room
        platform = "hackthebox" if args.htb else "tryhackme"
        with console.status(f"Searching the web for a '{name}' writeup..."):
            try:
                found = auto_writeup(
                    name, [s.name for s in recon.services], platform=platform)
            except WriteupError as exc:
                found = None
                console.print(f"[dim]writeup search failed: {exc}[/dim]")
        if found:
            writeup = found.text
            console.print(f"[green]Grounding on writeup:[/green] {found.source} "
                          f"[dim](flags redacted)[/dim]")
        else:
            console.print("[yellow]No usable writeup found — planning from recon "
                          "alone (hints may be less reliable).[/yellow]")
    tasks = None
    if args.tasks:
        from .platforms import PlatformError, load_tasks
        try:
            tasks = load_tasks(args.tasks)
        except PlatformError as exc:
            _fail(str(exc))
    llm = LLMClient(cfg)
    try:
        with console.status("Planning the solution map..."):
            session = build_session(llm, room=room, recon=recon,
                                    level=level, writeup=writeup, tasks=tasks)
    except (PlannerError, ConfigError) as exc:
        _fail(str(exc))
    except Exception as exc:
        _fail(f"Planner call failed: {exc}")

    session.save()
    set_active(session.slug)
    console.print(Panel.fit(
        f"[bold]{session.room}[/bold]  ({session.ip})\n{session.summary}\n\n"
        f"{len(session.stages)} stages mapped. Level: {session.level}.\n"
        f"Ask for your first nudge with:  [cyan]sherpa coach[/cyan]",
        title="Session ready", border_style="green"))


def cmd_coach(args) -> None:
    cfg = _load(args)
    try:
        slug = resolve_slug(args.room)
        session = Session.load(slug)
    except FileNotFoundError as exc:
        _fail(str(exc))

    look = read_tail(slug) if args.look else None
    if args.look and look is None:
        console.print("[dim]No terminal log yet — run `sherpa watch` first. "
                      "Giving a hint without it.[/dim]")

    message = " ".join(args.message).strip()
    llm = LLMClient(cfg)
    try:
        hint = give_hint(session, llm, message=message,
                         stage_id=args.stage, look_context=look)
    except ValueError as exc:
        _fail(str(exc))

    tag = "answer" if hint.exhausted else f"rung {hint.rung}/5 · {hint.label}"
    body = f"[bold]{hint.stage_objective}[/bold]\n\n{hint.text}"
    if hint.playbook_id:
        body += (f"\n\n[dim]📖 Want the method behind this? "
                 f"sherpa playbook {hint.playbook_id}[/dim]")
    console.print(Panel(body, title=f"{session.room} · {tag}",
                        border_style="red" if hint.exhausted else "cyan"))
    if not hint.exhausted:
        console.print("[dim]Still stuck? Ask again to go one rung deeper, "
                      "or describe what you tried.[/dim]")


def cmd_status(args) -> None:
    try:
        slug = resolve_slug(args.room)
        session = Session.load(slug)
    except FileNotFoundError as exc:
        _fail(str(exc))

    table = Table(title=f"{session.room}  ({session.ip})", header_style="bold")
    table.add_column("#", justify="right")
    table.add_column("stage")
    table.add_column("objective")
    table.add_column("revealed", justify="center")
    for i, stage in enumerate(session.stages, 1):
        dots = "●" * stage.revealed + "○" * (len(stage.ladder) - stage.revealed)
        table.add_row(str(i), stage.id, stage.objective, dots)
    console.print(table)
    console.print(f"[dim]{session.summary}[/dim]")


def cmd_reset(args) -> None:
    try:
        slug = resolve_slug(args.room)
        session = Session.load(slug)
    except FileNotFoundError as exc:
        _fail(str(exc))
    targets = ([session.stage_by_id(args.stage)] if args.stage else session.stages)
    for stage in targets:
        if stage is None:
            _fail(f"No stage '{args.stage}' in this session.")
        stage.revealed = 0
    session.save()
    scope = args.stage or "all stages"
    console.print(f"[green]Reset {scope}.[/green] The ladder starts fresh.")


def cmd_watch(args) -> None:
    slug = resolve_slug(args.room)
    try:
        path = start_capture(slug)
    except CaptureError as exc:
        _fail(str(exc))
    console.print(f"[green]Watching this pane[/green] -> {path}\n"
                  "Now `sherpa coach --look` can see what you've tried. "
                  "Stop with `sherpa unwatch`.")


def cmd_unwatch(args) -> None:
    stop_capture()
    console.print("[green]Stopped capturing.[/green]")


def cmd_ingest(args) -> None:
    from .knowledge import Knowledge
    embedder = None
    if args.embed:
        from .embedders import default_embedder
        try:
            embedder = default_embedder()
        except ImportError as exc:
            _fail(str(exc))
    paths: list[Path] = []
    for ref in args.paths:
        if ref.startswith(("http://", "https://")):
            text = _load_writeup(ref)
            kb = Knowledge(embedder=embedder)
            n = kb.ingest(ref, text or "")
            kb.close()
            console.print(f"[green]Ingested[/green] {ref}: {n} chunks "
                          f"(flags and credentials redacted).")
            continue
        p = Path(ref).expanduser()
        if p.is_dir():
            paths += sorted([*p.glob("*.md"), *p.glob("*.txt")])
        elif p.is_file():
            paths.append(p)
        else:
            console.print(f"[yellow]Skipping[/yellow] {ref}: not found.")
    if paths:
        kb = Knowledge(embedder=embedder)
        total = 0
        for p in paths:
            text = p.read_text(encoding="utf-8", errors="replace")
            total += kb.ingest(p.name, text)
        kb.close()
        extra = " with embeddings" if embedder else ""
        console.print(f"[green]Ingested[/green] {len(paths)} file(s): "
                      f"{total} chunks{extra} (flags and credentials redacted).")


def cmd_search(args) -> None:
    from .knowledge import DB_PATH, Knowledge
    if not DB_PATH.is_file():
        _fail("Knowledge base is empty. Add writeups with `sherpa ingest <path>`.")
    kb = Knowledge()
    hits = kb.search(" ".join(args.query), k=args.k)
    kb.close()
    if not hits:
        console.print("No matches.")
        return
    for h in hits:
        console.print(Panel(h.text, title=f"📄 {h.source}", border_style="blue"))


def cmd_playbooks(args) -> None:
    from . import playbooks as pb
    books = pb.load_all()
    if not books:
        console.print("No playbooks found. Check the playbooks/ directory.")
        return
    table = Table(title="Teaching playbooks", header_style="bold")
    table.add_column("id")
    table.add_column("domain")
    table.add_column("title")
    for book in books:
        table.add_row(book.id, book.domain, book.title)
    console.print(table)
    console.print("[dim]Read one with:  sherpa playbook <id>[/dim]")


def cmd_playbook(args) -> None:
    from rich.markdown import Markdown

    from . import playbooks as pb
    book = pb.get(args.id)
    if book is None:
        _fail(f"No playbook '{args.id}'. Run `sherpa playbooks` to list them.")
    console.print(Panel(Markdown(book.body), title=f"📖 {book.title}",
                        border_style="green", subtitle=f"domain: {book.domain}"))
    try:
        session = Session.load(resolve_slug(args.room))
        if book.id not in session.viewed_playbooks:
            session.viewed_playbooks.append(book.id)
            session.save()
    except FileNotFoundError:
        pass


def cmd_mcp(args) -> None:
    from .mcp_server import serve
    serve()


def cmd_dashboard(args) -> None:
    from .dashboard import build
    out = STATE_DIR / "dashboard.html"
    out.write_text(build(), encoding="utf-8")
    console.print(f"[green]Dashboard written:[/green] {out}")
    if args.open:
        import webbrowser
        webbrowser.open(out.as_uri())


def cmd_rooms(args) -> None:
    slugs = list_sessions()
    if not slugs:
        console.print("No sessions yet. Start one with `sherpa scan <target>`.")
        return
    for slug in slugs:
        try:
            s = Session.load(slug)
            done = sum(1 for st in s.stages if st.exhausted)
            console.print(f"  [bold]{slug}[/bold]  {s.ip}  "
                          f"({done}/{len(s.stages)} stages solved)")
        except Exception:
            console.print(f"  [bold]{slug}[/bold]  [dim](unreadable)[/dim]")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="sherpa", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=f"sherpa {__version__}")
    p.add_argument("--config", help="path to a sherpa.yaml")
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("init", help="set up config and check your toolbox").set_defaults(func=cmd_init)
    sub.add_parser("providers", help="test provider connectivity").set_defaults(func=cmd_providers)

    sc = sub.add_parser("scan", help="recon a box and build its hint ladder")
    sc.add_argument("target", nargs="?", help="IP or hostname of the lab box")
    sc.add_argument("--htb", action="store_true",
                    help="use your spawned HackTheBox machine's IP (needs HTB_TOKEN)")
    sc.add_argument("--room", help="name for this session (defaults to the host)")
    sc.add_argument("--name", help="the box's real name, for --find-writeup search")
    sc.add_argument("--writeup", help="URL or file to ground the path in")
    sc.add_argument("--find-writeup", action="store_true",
                    help="search the web for a writeup to ground the plan (needs --name or --htb)")
    sc.add_argument("--tasks", help="file of room task questions to guide the plan")
    sc.add_argument("--level", choices=["beginner", "intermediate", "advanced"])
    sc.add_argument("--fast", action="store_true", help="top-1000 ports instead of all")
    sc.add_argument("--show-recon", action="store_true", help="print raw recon")
    sc.add_argument("--yes", action="store_true", help="confirm a public target")
    sc.set_defaults(func=cmd_scan)

    co = sub.add_parser("coach", help="get the next graded hint")
    co.add_argument("message", nargs="*", help="what you're stuck on (optional)")
    co.add_argument("--room")
    co.add_argument("--stage", help="ask about a specific stage id")
    co.add_argument("--look", action="store_true", help="let the coach read your terminal log")
    co.set_defaults(func=cmd_coach)

    nx = sub.add_parser("next", help="shortcut for the next hint")
    nx.add_argument("--room")
    nx.set_defaults(func=lambda a: cmd_coach(argparse.Namespace(
        message=[], room=a.room, stage=None, look=False, config=a.config)))

    st = sub.add_parser("status", help="progress on the current room")
    st.add_argument("--room")
    st.set_defaults(func=cmd_status)

    rs = sub.add_parser("reset", help="put the ladder back to the start")
    rs.add_argument("--room")
    rs.add_argument("--stage", help="reset just one stage")
    rs.set_defaults(func=cmd_reset)

    wa = sub.add_parser("watch", help="capture this tmux pane for coach --look")
    wa.add_argument("--room")
    wa.set_defaults(func=cmd_watch)

    sub.add_parser("unwatch", help="stop capturing").set_defaults(func=cmd_unwatch)
    sub.add_parser("rooms", help="list saved sessions").set_defaults(func=cmd_rooms)

    sub.add_parser("playbooks", help="list the teaching playbooks").set_defaults(func=cmd_playbooks)
    pbk = sub.add_parser("playbook", help="read one teaching playbook")
    pbk.add_argument("id", help="playbook id (see `sherpa playbooks`)")
    pbk.add_argument("--room")
    pbk.set_defaults(func=cmd_playbook)

    ing = sub.add_parser("ingest", help="add writeups to the knowledge base (redacted)")
    ing.add_argument("paths", nargs="+", help="files, directories, or URLs")
    ing.add_argument("--embed", action="store_true",
                     help="also compute embeddings for semantic search (needs the embeddings extra)")
    ing.set_defaults(func=cmd_ingest)

    se = sub.add_parser("search", help="search ingested writeups")
    se.add_argument("query", nargs="+")
    se.add_argument("-k", type=int, default=5, help="number of results")
    se.set_defaults(func=cmd_search)

    db = sub.add_parser("dashboard", help="write an HTML progress dashboard")
    db.add_argument("--open", action="store_true", help="open it in your browser")
    db.set_defaults(func=cmd_dashboard)

    sub.add_parser("mcp", help="run the MCP server (for Claude Code & co.)").set_defaults(
        func=cmd_mcp)
    return p


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        args.func(args)
    except KeyboardInterrupt:
        err.print("\n[dim]interrupted[/dim]")
        sys.exit(130)


if __name__ == "__main__":
    main()
