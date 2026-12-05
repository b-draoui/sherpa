# Architecture

Sherpa is a small command-line program with four moving parts: a scope guard, a
recon runner, a planner, and a coach. They're wired together by the CLI and a
per-room session file. This document walks through each and explains the choices
that aren't obvious.

## The flow

```
scan ──▶ scope.check_target ──▶ recon.run_recon ──▶ planner.build_session ──▶ save
                                                                                │
coach ──▶ session.load ──▶ coach.give_hint ──▶ (stored rung | reworded rung) ◀─┘
```

`scan` is the expensive, once-per-box command. `coach` is cheap and runs many
times. Splitting them this way is what keeps the token cost near zero.

## Modules

**`config.py`** — loads defaults, overlays a `sherpa.yaml` if present, and reads
API keys from the environment (never from the YAML). Keys are looked up lazily,
so you only need a key for the provider you actually use.

**`scope.py`** — the safety gate. Normalises a target (handles URLs and
`host:port`), resolves it, and checks it against the allowlist. Returns a result
the caller must honour; it does not act on anything itself. Covered by tests.

**`recon.py`** — the only code that touches the target. Runs `nmap -sV` (full or
top-1000 ports) and parses the XML with the standard library, then does a passive
HTTP fingerprint on any web port. Degrades gracefully: no nmap means an HTTP probe
only and a note in the output, not a crash. Commands are built in Python from the
scope-checked IP — the model is never involved here.

**`llm.py`** — a provider-agnostic client. One path speaks the OpenAI
chat-completions API, which covers Groq, Gemini (via its compatibility endpoint),
OpenAI, OpenRouter, and a local Ollama. A second path handles Anthropic's native
Messages API. Callers ask for a *role* ("planner" or "coach") and get text back;
they never learn which vendor answered. Each role has a primary model and a list
of fallbacks. A 429 or 5xx is retried with backoff (honouring `Retry-After`); if the
model stays unavailable, the client moves to the next fallback the user has a key
for. Successful calls are counted per provider per day in `~/.sherpa/usage.json`,
which `sherpa providers` reports.

**`prompts.py`** — the planner and coach system prompts. The pedagogy — nudge
first, answer last, never leak a flag — lives here as much as in the code, so
it's easy to read and tune in one place.

**`planner.py`** — sends recon (and an optional writeup) to the planner model and
parses the returned JSON into stages. Each stage carries four graded hints plus
an answer. The parser pads short ladders so a stage always has a predictable five
rungs, and it tolerates the messy JSON that free models sometimes emit
(`utils.extract_json`).

**`coach.py`** — the hint ladder state machine. Each request advances the current
stage by one rung. A plain "give me a hint" returns the stored rung text with no
model call. A specific question advances the same rung but asks the coach model to
reword it to fit the question — capped so it can never reveal a deeper rung. If
the provider is unavailable, it falls back to the stored text rather than failing.

**`session.py`** — persistence. One JSON file per room under
`~/.sherpa/sessions/`, holding the solution map and each stage's `revealed`
counter. This is why progress survives between sessions and why most hints are
free: the rung text is already on disk.

**`capture.py`** — optional tmux integration. `sherpa watch` runs `tmux pipe-pane`
to mirror the current pane to a log; `coach --look` reads its tail. On-demand by
design — nothing is read unless you ask.

**`cli.py`** — argument parsing and presentation (via `rich`). Thin: it validates
input, calls the modules above, and formats the result.

**`playbooks.py`** — loads the Markdown teaching playbooks from `playbooks/` and
scores them against a box's services, ports, and text. The planner lists the
relevant ones in its prompt so hints line up with a real method; the coach
attaches the single best match to each hint as a pointer.

**`knowledge.py`** — the writeup knowledge base. Redacts flags, long hashes, and
credentials on ingest (the redaction has its own tests — it's safety-critical),
chunks the text, and stores it in SQLite with FTS5 (with a LIKE fallback where
FTS5 isn't compiled in). `grounding_for` returns the most relevant chunks for the
planner. Embedding search is intentionally left as an optional extra rather than
a hard dependency.

**`dashboard.py`** — turns all sessions plus the playbook library into one
self-contained HTML page: per-room progress and a skill tree. `render_html` is a
pure function so it's testable without touching disk.

**`embedders.py`** — optional semantic-search support. Vector packing and cosine
are plain Python (the `array` module), so the core needs no numpy; only the
embedding *model* (sentence-transformers) is an extra dependency, loaded lazily.
`knowledge.py` uses it to store per-chunk vectors and rank by meaning, falling
back to keyword search when the model isn't installed.

**`writeups.py`** — optional auto-grounding. Given a box name, it searches the web
(DuckDuckGo's HTML endpoint), fetches candidate writeups, strips them to text,
redacts flags and credentials, and cross-checks against the recon services to
avoid grounding on the wrong box. It reads public writeups only — no exploitation,
nothing submitted. The learner never sees the writeup; it only feeds the planner.

**`platforms.py`** — learning-platform integration. A HackTheBox client resolves
your spawned machine's name and IP from its API (`_parse_active` is the testable
core); `load_tasks` reads a room's task questions to feed the planner. It reads
only what you're authorised to see — no scraping behind logins, no submitting.

**`mcp_server.py`** — a dependency-free MCP server over stdio so Sherpa works
inside Claude Code and similar agents. Tool handlers reuse the modules above;
`handle_request` is a pure dispatcher (unit-tested) and `serve` is the thin stdio
loop. The bundled skill and slash commands under `skills/` and `commands/` carry
the coaching behaviour.

## Why a planner instead of an autonomous solver

An earlier design had an "oracle" that solved the box live and then rationed what
it revealed. We dropped it for two reasons. First, autonomous agents still fail a
fair share of medium boxes, and a coach that's confidently wrong is worse than
none. Second, a live-solving agent is exactly the auto-exploitation capability we
want to stay away from. The planner instead produces a *map* from recon plus
optional writeup grounding — cheaper, more predictable, and it never needs to run
an exploit to know roughly where the path goes. When recon is thin, the planner is
told to flag its guesses as guesses rather than dress them up.

## Extending it

- **A new provider** usually needs nothing — if it speaks the OpenAI API, add it
  under `providers` in `sherpa.yaml` with its `base_url` and key env var.
- **A new recon tool** goes in `recon.py` as a fixed function with validated
  arguments. Never let a model assemble the command.
- **A new command** is a `cmd_*` function plus a subparser in `cli.py`.
