---
id: csrf
domain: web
title: Cross-site request forgery
triggers:
  services: [http, https]
  ports: [80, 443, 8080]
  keywords: [csrf, token, state, form, referer, samesite]
tools: [burp]
---

## The idea
CSRF makes a logged-in victim's browser send a request they didn't intend. On a
box it's usually about understanding why a protection is missing or weak. The
skill is reading how an app defends state-changing actions and spotting the gap.

## How to approach it
Find the actions that change state — change email, change password, transfer
something. Look at how each request is protected: an unpredictable token, a check
on where the request came from, a cookie attribute. Then reason about whether an
attacker's page could reproduce that request. The question is always: what does
this action require that an outside page couldn't supply?

## Signals you're on the right track
You can name the protection on a sensitive action and say whether it actually
stops an off-site request.

## Pitfalls
Confusing CSRF with XSS. Assuming a token present means a token checked. Testing a
read action, which rarely matters, instead of a state-changing one.
