---
id: auth-bypass
domain: web
title: Authentication and logic bypasses
triggers:
  services: [http, https]
  ports: [80, 443, 8080]
  keywords: [login, auth, bypass, session, password reset, logic]
tools: [burp]
---

## The idea
Not every way past a login is a cracked password. Apps leak accounts, mishandle
password resets, trust a hidden field, or skip a step you can skip too. The skill
is reading the authentication flow as a sequence of checks and finding the one
that can be removed or reordered.

## How to approach it
Map the whole flow in a proxy: what each request sends, what the server trusts,
what order steps happen in. Look for the usual weak spots — a registration that
leaks which usernames exist, a reset token that's predictable or reusable, a
multi-step flow where step two doesn't re-check step one, a role or price set in
a request you can edit. Test one assumption at a time.

## Signals you're on the right track
You can name a specific trust the flow places in something you control, and
you've got past a check without the intended secret.

## Pitfalls
Fixating on cracking the password when the reset flow is the soft spot. Not
watching the requests, so you miss an editable field. Forgetting that account
enumeration is itself a finding that feeds the next step.
