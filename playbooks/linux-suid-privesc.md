---
id: linux-suid-privesc
domain: privesc
title: Linux privesc through SUID binaries
triggers:
  keywords: [suid, setuid, privesc, binary, root, perm]
tools: [find]
---

## The idea
A SUID binary runs as its owner, often root, no matter who starts it. If one of
them can be made to do something general — read a file, run a command, spawn a
shell — you borrow its privileges. The skill is enumerating them and recognising
which are abusable.

## How to approach it
List the files with the SUID bit set and compare them against what's normal. Focus
on anything unusual or any standard tool that has a known way to break out into a
shell or read arbitrary files. The question for each is simple: can I make this
run-as-root program do something it wasn't meant to, on my behalf.

## Signals you're on the right track
You've found a SUID binary that isn't a standard harmless one and you can explain
how it would run something as its owner.

## Pitfalls
Scanning the list without comparing to a baseline of normal SUID files. Overlooking
a well-known binary that has a documented breakout. Jumping to kernel exploits
before finishing this check.
