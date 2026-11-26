---
id: linux-privesc
domain: privesc
title: Escalating privileges on Linux
triggers:
  services: [ssh]
  ports: [22]
  keywords: [privesc, root, sudo, suid, cron, kernel, linux, shell, foothold]
tools: [linpeas, sudo]
---
## The idea
You have a shell as a low-privileged user and you want root. Privilege escalation
is almost always about finding one thing the system trusts that it shouldn't.
The skill is systematic enumeration of *yourself* — what can this user do, own,
or influence — rather than guessing at exploits.

## How to approach it
Work through the usual sources of trust, one at a time. What can you run with
`sudo`? Which files have the SUID bit and run as someone else? What scheduled
jobs run as root, and can you influence any file they touch? What's in your
environment — readable configs, credentials in history or world-readable files,
a writable path? Enumeration scripts speed this up, but read their output and
understand *why* each finding matters, or you'll miss the one that counts.

## Signals you're on the right track
You've found something that runs or is owned by a higher-privileged user and that
you can influence. You can explain the trust you're about to abuse.

## Pitfalls
Running an enumeration script and skimming past the one highlighted line that
matters. Jumping to kernel exploits first — they're loud and often unnecessary
when a misconfigured sudo rule is sitting right there. Not checking the obvious:
reused passwords, and credentials sitting in config or history files.
