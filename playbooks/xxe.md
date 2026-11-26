---
id: xxe
domain: web
title: XML external entity injection
triggers:
  services: [http, https]
  ports: [80, 443, 8080]
  keywords: [xxe, xml, entity, doctype, soap, upload, svg]
tools: [burp]
---

## The idea
If an app parses XML you send and its parser resolves external entities, you can
make it read files or make requests. The learning goal is to recognise where XML
flows into the app and to understand what an entity is before you weaponise it.

## How to approach it
Find the XML inputs: a SOAP endpoint, an import feature, a file format that's XML
underneath (many document and image formats are). Confirm the parser reflects a
simple, harmless entity you define, so you know it resolves them at all. From
there, reason about what the parser could be made to pull in, and whether the
result comes back to you or is blind.

## Signals you're on the right track
You've confirmed the parser resolves a custom entity, and you know whether output
is reflected or blind.

## Pitfalls
Missing XML inputs hidden inside file formats. Assuming it's exploitable before
confirming entities resolve. Not planning for the blind case, which needs an
out-of-band confirmation.
