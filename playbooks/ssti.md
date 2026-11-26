---
id: ssti
domain: web
title: Server-side template injection
triggers:
  services: [http, https]
  ports: [80, 443, 8080]
  keywords: [ssti, template, jinja, twig, render, curly, injection]
tools: [burp]
---

## The idea
When user input is dropped into a server-side template and then rendered, you may
be able to inject template syntax the engine evaluates. The first and most
important skill is detecting it and identifying *which* engine, because every
engine behaves differently.

## How to approach it
Find places where your input is echoed into a rendered page — a name, a subject, a
profile field. Send a tiny bit of template arithmetic and see whether the server
evaluates it rather than printing it literally. If it does, work out which engine
you're facing from how it reacts to different syntax. Only once you've identified
the engine does it make sense to reason about what it exposes.

## Signals you're on the right track
You've confirmed the server evaluates template syntax, and you've identified the
engine.

## Pitfalls
Confusing SSTI with XSS — one runs on the server, one in the browser. Guessing the
engine instead of fingerprinting it. Reaching for an exploit string before you
know what engine it's for.
