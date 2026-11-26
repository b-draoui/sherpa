---
id: windows-privesc-enum
domain: privesc
title: Enumerating a Windows box for privesc
triggers:
  keywords: [windows, privesc, whoami, privilege, winpeas]
tools: [winpeas]
---

## The idea
Windows privilege escalation starts, like Linux, with systematic enumeration of
your own account and the system's weak spots. The skill is knowing the categories
to check so you don't miss the one that matters.

## How to approach it
Establish who you are and what privileges your token holds. Then work through the
usual categories: service misconfigurations, scheduled tasks, writable paths,
stored credentials, and the privileges your account carries. Automated scripts
speed this up, but read their output and understand why each flagged item matters —
the categories below each have their own playbook.

## Signals you're on the right track
You can state your privileges and you've checked each privesc category rather than
fixating on one.

## Pitfalls
Running an enumeration script and skimming the highlights. Fixating on a kernel
exploit before checking configuration issues. Not reading your own token
privileges, which are sometimes the whole answer.
