# Sherpa

**A CTF coach that guides you up the box instead of climbing it for you.**

A sherpa is the guide who knows the mountain. They walk ahead, point out the next
hold, and warn you before a bad step — but they don't carry you to the summit. You
make the climb. That's exactly what this tool does for a hacking practice box: it
knows the route, and it gives you the smallest hint that keeps you moving, never
the answer.

Most AI security tools do the opposite. They scan a target, find the
vulnerabilities, run the exploits, and hand you the flag. Impressive to watch, and
you learn almost nothing. Sherpa is for people who want to *get better* at
TryHackMe, HackTheBox, and similar labs — not just tick a box off.

```
$ sherpa coach
╭────────────────────── Blue · rung 1/5 · nudge ───────────────────────╮
│ Map the open services                                                │
│                                                                      │
│ Start by seeing what's listening before anything else.               │
╰──────────────────────────────────────────────────────────────────────╯
Still stuck? Ask again to go one rung deeper, or describe what you tried.
```

---

## Table of contents

- [Who this is for](#who-this-is-for)
- [How it thinks](#how-it-thinks)
- [What's inside](#whats-inside)
- [Requirements](#requirements)
- [Install, step by step](#install-step-by-step)
- [Getting a free API key](#getting-a-free-api-key)
- [Your first box](#your-first-box)
- [All the commands](#all-the-commands)
- [Configuration](#configuration)
- [Using Sherpa inside Claude Code](#using-sherpa-inside-claude-code)
- [Is this legal / safe?](#is-this-legal--safe)
- [Adding your own playbooks](#adding-your-own-playbooks)
- [How it works under the hood](#how-it-works-under-the-hood)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

---

## Who this is for

You, if you're learning offensive security on practice platforms and you keep
hitting one of two walls:

- you get stuck, and your only options are to stare at it for two hours or open a
  full writeup that spoils the whole box, or
- you finish a box by following a walkthrough and realise you couldn't do the next
  one on your own.

Sherpa sits between those. It helps you exactly as much as you need to keep
learning, and no more.

It is **not** an auto-exploitation tool, a flag grabber, or a way to skip the
work. If that's what you want, this isn't it.

---

## How it thinks

Three ideas drive the whole design.

**You ask; it doesn't watch.** Sherpa doesn't sit over your shoulder and interrupt
the moment you pause. You call it when *you* decide you're stuck. That matters:
realising you're stuck and putting words to *where* is already half the skill of
pentesting. (There's a safety net — `sherpa coach --look` lets it read what you've
tried — but only when you ask.)

**Hints come in five rungs.** Each time you ask about the same stage, you get one
step more specific:

| rung | what you get |
|------|--------------|
| 1 | a nudge toward the right area — no tool named |
| 2 | the tool or the place to look |
| 3 | the technique or vulnerability class, concretely |
| 4 | an almost-exact command |
| 5 | the answer, spelled out |

You control the pace. Sherpa never jumps ahead, and most of the time it stops at
rung 1 or 2 because that's all you needed.

**It plans, it doesn't attack.** Sherpa runs light reconnaissance (a port scan and
a look at any web server) to understand the box, then works out the likely path
and writes the hint ladder. It never runs an exploit, brute-forces a login, or
fuzzes anything — that part is yours, because that's the part worth learning.

---

## What's inside

**The coach** — the hint loop above.

**Teaching playbooks** — a library of 50+ short guides on *how to learn* a
technique, from web content discovery to Active Directory. They explain the method
and the common mistakes, with no flags and no copy-paste exploits. When a hint
touches a technique, it points you at the matching playbook so you can understand
the ground under it. Read one any time with `sherpa playbook <name>`.

**A writeup knowledge base** — feed Sherpa writeups you're learning from with
`sherpa ingest`. It strips out anything that looks like a flag, hash, or password,
then stores them locally. When you later scan a box, the planner uses the most
relevant bits as background so its hints track a real method. Nothing leaves your
machine. Sherpa can also find a writeup for you with `sherpa scan --name <box>
--find-writeup`: it searches the web, strips the flags, and grounds the plan on
it — you never see the writeup, it only feeds the hint engine. Works best on older
or retired boxes, where writeups legitimately exist.

**A progress dashboard** — `sherpa dashboard` writes an HTML page showing how far
each box is solved and a skill tree that fills in as you work.

**Claude Code plugin** — Sherpa ships as a plugin with an MCP server, so an AI
agent can coach you through a box with the same nudge-first rules. See
[below](#using-sherpa-inside-claude-code).

---

## Requirements

- **Python 3.9 or newer.** Check with `python3 --version`.
- **[nmap](https://nmap.org)** — recommended, for service detection. On Kali it's
  already there; otherwise `sudo apt install nmap` or the equivalent.
- **[tmux](https://github.com/tmux/tmux)** — optional, only for `coach --look`.
- **One free API key** for a language model (NVIDIA's, ideally). More on that
  below.

---

## Install, step by step

```bash
# 1. get the code
git clone https://github.com/b-draoui/sherpa.git
cd sherpa

# 2. make a virtual environment (Ubuntu, Debian and Kali refuse a plain
#    `pip install`, and this keeps Sherpa's packages out of your system Python)
sudo apt install python3-venv      # once, if it's missing
python3 -m venv .venv
source .venv/bin/activate

# 3. install it (this adds the `sherpa` command)
pip install -e .

# 4. set up the config folder and check your tools
sherpa init
```

`sherpa init` creates a `~/.sherpa/` folder, writes a starter config there, and
tells you whether nmap and tmux are installed.

Each new terminal needs `source .venv/bin/activate` (run in the sherpa folder)
before the `sherpa` command works.

Want semantic search over your writeups (optional, heavier)? Install the extra:

```bash
pip install -e '.[embeddings]'
```

---

## Getting a free API key

Sherpa needs a language model to plan and to reword hints. Every default is free,
and the models are picked for how well they actually do on security work:

| role | tried in this order |
|------|---------------------|
| planner (once per box) | GLM-5.3 → DeepSeek V4 Pro (NVIDIA) → Nemotron 3 Ultra → Gemma 4 31B (OpenRouter) → Gemini Flash → gpt-oss-120b (Groq) |
| coach (rewording hints) | DeepSeek V4.1 Flash (NVIDIA) → Nemotron 3 Ultra → Gemma 4 31B (OpenRouter) → Gemini Flash → gpt-oss-120b (Groq) |

GLM-5.3 and DeepSeek V4 are the strongest open-weight models on independent cyber
evaluations; NVIDIA serves the full-size versions for free, so **the NVIDIA key is
the one that matters**. OpenRouter's free list changes often and is weaker on security;
it's there so a busy NVIDIA endpoint doesn't stop you. Gemini and Groq come last.

1. Get a free NVIDIA key at <https://build.nvidia.com> (sign in, then "Get API Key").
2. Get a free OpenRouter key at <https://openrouter.ai/keys> as a backup.
3. Copy the example environment file and paste the keys in:
   ```bash
   cp .env.example .env
   ```
   ```
   NVIDIA_API_KEY=nvapi-...
   OPENROUTER_API_KEY=sk-or-...
   ```
4. Check it works:
   ```bash
   sherpa providers
   ```
   You should see the providers reachable and each role's model chain. A model id a
   provider stopped serving is flagged in yellow, so you can swap it in `sherpa.yaml`.

A busy model is retried, then Sherpa moves down the list and skips any provider you
have no key for. `GEMINI_API_KEY` and `GROQ_API_KEY` are optional extra backups. Or
run fully offline with a local [Ollama](https://ollama.com) model.

### How many boxes a day does the free tier cover?

A box costs one planner call at `sherpa scan`, plus one call each time you ask
`sherpa coach` a *specific* question. A plain `sherpa coach` / `sherpa next` serves
the stored hint and costs nothing. A typical box lands around 10 to 20 calls.
NVIDIA's free endpoint has no daily cap (about 40 calls a minute), so two or three
boxes a day is easy; OpenRouter's backup adds 50 calls a day on top.
`sherpa providers` shows how many calls you've made today.

---

## Your first box

Connect to your lab's VPN (the TryHackMe or HackTheBox one), pick an **easy box
you already know**, and grab its IP.

```bash
# build the hint ladder for the box
sherpa scan 10.10.11.5 --room blue

# you're stuck — get the smallest nudge
sherpa coach

# still stuck — one rung deeper
sherpa coach

# ask about something specific
sherpa coach "I ran nmap but gobuster finds nothing on port 80"

# see how far along you are
sherpa status
```

A couple of shortcuts worth knowing from the start:

```bash
# on HackTheBox, let Sherpa pull your spawned machine's IP (needs HTB_TOKEN)
sherpa scan --htb

# let Sherpa find a writeup on the web to ground the plan (needs the box name)
sherpa scan 10.10.11.5 --name Blue --find-writeup

# on TryHackMe, feed it the room's task questions as a skeleton of the path
sherpa scan 10.10.11.5 --tasks tasks.txt

# or ground the plan in a writeup you already have (flags are ignored)
sherpa scan 10.10.11.5 --writeup ./blue-writeup.md
```

The point of the first run is to check the hints actually climb cleanly from vague
to specific. If one derails, that's useful — it tells you exactly what to tune.

---

## All the commands

| command | what it does |
|---------|--------------|
| `sherpa init` | set up config and check your toolbox |
| `sherpa providers` | test which model providers are reachable |
| `sherpa scan <target>` | recon a box and build its hint ladder |
| `sherpa coach [message]` | get the next graded hint |
| `sherpa next` | shortcut for the next hint |
| `sherpa status` | how far each stage is revealed |
| `sherpa reset [--stage id]` | put the ladder back to the start |
| `sherpa watch` / `unwatch` | capture your terminal for `coach --look` |
| `sherpa rooms` | list your saved sessions |
| `sherpa playbooks` | list the teaching playbooks |
| `sherpa playbook <id>` | read one playbook |
| `sherpa ingest <path/url>` | add writeups to the knowledge base (redacted) |
| `sherpa search <query>` | search your ingested writeups |
| `sherpa dashboard [--open]` | write the HTML progress page |
| `sherpa mcp` | run the MCP server (for Claude Code and similar) |

Every command takes `--room <name>` to say which box you mean; without it, Sherpa
uses the one you last scanned.

---

## Configuration

`sherpa init` writes `~/.sherpa/sherpa.yaml`. Everything has a sensible default,
so you only touch what you want to change. The parts that matter:

```yaml
level: beginner          # beginner | intermediate | advanced — sets how much
                         # each hint spells out

scope:                   # Sherpa refuses to touch anything outside these ranges
  allow:
    - 10.0.0.0/8         # the private ranges where lab VPNs live
    - 172.16.0.0/12
    - 192.168.0.0/16
  allow_public: false    # keep false unless you own the target

profiles:                # which model does what
  planner: { provider: gemini, model: gemini-flash-latest }
  coach:   { provider: gemini, model: gemini-flash-latest }
```

The `planner` runs once per box and does the heavy thinking, so give it a capable
model. The `coach` just rewords hints, so it can be lighter or cheaper. You can
point them at different providers.

---

## Using Sherpa inside Claude Code

Sherpa is a Claude Code plugin. Its MCP server exposes `sherpa_scan`,
`sherpa_hint`, `sherpa_status`, `sherpa_playbook`, and `sherpa_search` as tools,
and a bundled skill teaches the agent the one rule: relay the nudge, never solve
the step.

Point Claude Code at the repo (it reads `.mcp.json`), or run the server yourself:

```bash
sherpa mcp
```

Then say "I'm stuck on this box" and the agent coaches instead of solving.

---

## Is this legal / safe?

Sherpa is built for boxes you're allowed to test — TryHackMe, HackTheBox,
PortSwigger, or a range you own. Three things keep it on the right side of that
line:

- **It refuses targets outside your lab ranges.** Public addresses are blocked
  unless you deliberately opt in, and a resolve that lands outside your allowlist
  is rejected.
- **It never runs exploits.** Recon only — the attacking is yours to do.
- **The language model never touches your shell.** Commands are built in code from
  a target that's already been scope-checked; there's no path for the model to run
  anything.

Full reasoning is in [docs/SAFETY.md](docs/SAFETY.md). Read it before you change
the scope settings. Scanning systems you don't own or aren't authorised to test is
illegal in most places — keep it to the practice platforms.

---

## Adding your own playbooks

Playbooks are plain Markdown files in `playbooks/`. To add one, copy an existing
file and edit the front matter and body:

```markdown
---
id: my-technique
domain: web
title: A short title
triggers:
  services: [http, https]
  ports: [80, 443]
  keywords: [some, words, that, hint, at, this]
tools: [burp]
---
## The idea
...
## How to approach it
...
## Pitfalls
...
```

The `triggers` decide when Sherpa considers your playbook relevant to a box. Keep
the content about *method*, not flags or ready-made exploits — that's the house
style, and the test suite checks for it.

---

## How it works under the hood

```
          target (in scope only)
                │
          ┌─────▼─────┐   fixed commands, no model involved
          │   recon   │   nmap + a passive HTTP look
          └─────┬─────┘
                │ services, versions
          ┌─────▼─────┐   one model call per box
          │  planner  │   → solution map: stages × 5 rungs
          └─────┬─────┘   (grounded by playbooks + your writeups)
                │ saved to ~/.sherpa/sessions/<room>.json
          ┌─────▼─────┐   mostly zero tokens — rungs are stored
   you ──▶│   coach   │──▶ one graded hint
          └───────────┘
```

Because the planner writes every rung up front, asking for a hint usually costs
nothing — Sherpa just serves the stored text. A model is called again only when
you ask a specific question and want the hint reworded. That's why a whole box
runs comfortably inside a free API tier. The longer version is in
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## Roadmap

- A `sherpa verify` that checks your own recon against the plan, so you can
  confirm your work without spending a hint
- Per-stage time tracking, to see where you actually get stuck over time
- More playbooks, and a small catalogue of known rooms for offline planning

---

## Contributing

Issues and pull requests welcome — new playbooks especially. The test suite
(`pytest`) covers the scope guard, the hint ladder, the redaction, and the
parsers; please keep it green and add tests for new behaviour. The scope guard and
the writeup redaction are safety-critical and should never regress.

## License

MIT — see [LICENSE](LICENSE).
