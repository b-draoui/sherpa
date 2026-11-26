---
id: xss
domain: web
title: Cross-site scripting
triggers:
  services: [http, https]
  ports: [80, 443, 8080]
  keywords: [xss, script, alert, reflected, stored, dom, javascript]
tools: [burp]
---

## The idea
XSS is getting the app to serve your script to someone's browser as if it were
part of the page. On a CTF it's often how you prove an input isn't sanitised, or
how you steal a session. The learning goal is to understand *where* your input
lands in the page and *what context* it lands in.

## How to approach it
Put a unique, harmless marker in each input and find where it reflects in the
response. The context decides everything: inside HTML text, inside an attribute,
inside a script block, inside a URL — each needs a different break-out. Work out
what the app filters and what it lets through. Separate reflected (echoed back
now) from stored (saved and served later to others) from DOM-based (the
client-side JavaScript does the unsafe thing).

## Signals you're on the right track
You know exactly where your input appears, in what context, and which characters
survive the filter.

## Pitfalls
Firing one payload everywhere instead of reading the reflection context. Missing
stored XSS because the effect shows up on a different page. Forgetting that DOM
XSS never touches the server response.
