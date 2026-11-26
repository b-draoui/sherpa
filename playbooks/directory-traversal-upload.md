---
id: directory-traversal-upload
domain: web
title: Chaining upload and inclusion
triggers:
  services: [http, https]
  ports: [80, 443, 8080]
  keywords: [upload, lfi, include, log poisoning, chain]
tools: [burp]
---

## The idea
Some boxes don't fall to a single bug but to two weak ones chained: a place you
can write content and a place that will read or execute it. The skill is seeing
how two unremarkable findings combine into something that matters.

## How to approach it
Keep an inventory of two things as you enumerate: where can you make the server
store content you control (an upload, a log it records your input into, a note
feature), and where can you make it read or include a file by path. Then ask
whether the write and the read can meet — whether something you can place ends up
somewhere something else will pull in. The art is noticing the pair.

## Signals you're on the right track
You've found both a write primitive and a read/include primitive, and you can see
whether they connect.

## Pitfalls
Judging each bug alone and dismissing both as low impact. Forgetting that logs and
other recorded inputs are a write primitive. Not mapping where writes actually
land on disk.
