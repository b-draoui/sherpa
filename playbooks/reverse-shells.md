---
id: reverse-shells
domain: post-exploitation
title: Getting and understanding reverse shells
triggers:
  keywords: [reverse shell, listener, nc, payload, callback]
tools: [nc]
---

## The idea
A reverse shell makes the target connect back to you, giving you command execution
over that connection. It's how most footholds become interactive. The skill is
understanding the two halves — your listener and the target's callback — and why a
given one works or doesn't.

## How to approach it
Set up a listener on a port you control and make the target connect back to it. The
right kind of shell depends on what's available on the target: different languages
and tools are present on different boxes, so you pick what fits. Understand the
pieces — your address, your port, the target's outbound path — so that when one
doesn't connect, you can reason about which piece failed instead of guessing.

## Signals you're on the right track
You have a listener ready and you understand why your chosen callback suits what's
on the target.

## Pitfalls
Copying a shell one-liner without knowing why it fits the target. Forgetting the
target needs an outbound path to you. Not checking your listener is actually
reachable.
