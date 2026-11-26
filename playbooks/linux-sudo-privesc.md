---
id: linux-sudo-privesc
domain: privesc
title: Linux privesc through sudo rules
triggers:
  keywords: [sudo, sudoers, privesc, root, nopasswd]
tools: [sudo]
---

## The idea
`sudo -l` tells you exactly what your user may run as someone else. A single
permissive rule is the most common Linux privesc on practice boxes, because so
many programs can be bent into running a shell once they run as root.

## How to approach it
List what you're allowed to run with sudo and as whom. For each allowed program,
ask whether it has a feature — an escape to a shell, a way to run a command, a way
to read or write a file — that turns running-as-root into a root shell. Many
ordinary tools do. Read any environment or path quirks the rule allows, because
those sometimes matter as much as the program itself.

## Signals you're on the right track
You have a specific sudo-allowed program and a concrete way it hands you a higher
privilege.

## Pitfalls
Not running the enumeration at all. Dismissing a program as harmless without
checking its known breakout. Ignoring environment-preserving or wildcard quirks in
the rule.
