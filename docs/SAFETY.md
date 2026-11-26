# Safety and scope

Sherpa runs reconnaissance against network targets. That is the same first step
an attacker takes, so the project is built to make misuse awkward and to keep
itself clearly on the side of a learning tool. This document explains the
controls and the reasoning, because you should understand them before you relax
any of them.

## What Sherpa will and won't do

**It will:** resolve a target, check it against an allowlist, run an nmap
service scan and a passive HTTP request, and reason about the likely path with a
language model.

**It won't:** run an exploit, brute-force a credential, fuzz an endpoint, upload
a payload, or execute any command a model proposes. The recon tool set is fixed
in Python. The model's output is text — hints — and nothing more.

That boundary is deliberate. Exploitation is the part you're supposed to learn,
and a tool that automates it would be both worse pedagogy and a genuinely
dual-use artifact. Sherpa stops at the edge of recon on purpose.

## The scope guard

Every target passes through `sherpa/scope.py` before anything touches it. A
target is accepted only if it resolves to an address inside one of the CIDR
ranges in `scope.allow`. The defaults are the private ranges where lab VPNs live:

```
10.0.0.0/8
172.16.0.0/12
192.168.0.0/16
```

- A **public** address is refused unless you set `scope.allow_public: true` *and*
  confirm with `--yes`. Even then, you are the one asserting you have permission.
- A **private** address outside your allowlist is also refused — that usually
  means a typo, and failing closed is safer than scanning your own LAN by
  accident.
- A hostname that doesn't resolve is an error, not a guess.

The guard is the single most important piece of the project. It has its own test
file (`tests/test_scope.py`), and those tests should never be allowed to regress.

## The model never gets a shell

A recurring risk in LLM-driven tooling is letting the model decide what command
to run and then running it. Sherpa never does this. `recon.py` builds each command
line from a constant template and a target that has already been scope-checked.
There is no code path from model output to command execution. If you extend
Sherpa, keep it that way: add tools as fixed Python functions, not as strings a
model fills in.

## Writeups

When you pass `--writeup`, Sherpa uses it to ground the plan. It is told to ignore
flags, passwords, and cracked hashes, and the prompt instructs it to point at
*where* a flag is rather than reproduce its value. Respect the source platforms'
rules: HackTheBox only permits writeups for retired machines, and TryHackMe asks
that shared writeups omit flags and credentials. Don't feed Sherpa material you
obtained against those rules.

## Your responsibility

Sherpa lowers the friction of practising on authorised labs. It does not and
cannot verify that you have permission to test a given host. Scanning or
attacking systems you don't own or aren't explicitly authorised to test is
illegal in most places. Keep it to the practice platforms it's built for.
