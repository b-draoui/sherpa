---
id: shell-stabilization
domain: post-exploitation
title: Stabilising and upgrading a shell
triggers:
  keywords: [shell, tty, stabilize, upgrade, pty]
---

## The idea
The first shell you get is usually rough: no tab completion, no job control, it
dies if you mistype. Before doing real work, you upgrade it to a proper
interactive terminal. The skill is knowing this is a step at all, and doing it
early.

## How to approach it
Once you have any shell, turn it into a fuller interactive one — spawn a proper
terminal, fix the terminal settings so your session behaves, and confirm you have
working control over it. Do this before you start enumerating for privesc, because
a stable shell makes everything after it faster and less error-prone.

## Signals you're on the right track
Your shell behaves like a normal terminal — history, completion, and it survives a
stray key — before you move on.

## Pitfalls
Working for an hour in a fragile shell. Losing progress when a raw shell dies. Not
fixing terminal sizing, which breaks interactive programs later.
