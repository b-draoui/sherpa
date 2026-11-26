---
id: default-credentials
domain: web
title: Default and weak credentials
triggers:
  services: [http, https]
  ports: [80, 443, 8080]
  keywords: [default, admin, credentials, login, password, panel]
tools: [hydra]
---

## The idea
A surprising number of boxes fall to a login no one changed: admin/admin, a
product's documented default, or a credential left in a config or page comment.
Before you attack a login cleverly, check whether it's simply open.

## How to approach it
Identify exactly what software the login belongs to, then look up its documented
default credentials. Check the obvious combinations and anything the app itself
leaks — comments, error messages, a readable config, a backup file. Keep a list of
every credential you find anywhere on the box, because the right door is often
opened by a password found behind a different one.

## Signals you're on the right track
You've identified the product and tried its real defaults, and you're collecting
every credential the box leaks.

## Pitfalls
Brute-forcing before trying the documented default. Not identifying the product,
so you guess the wrong defaults. Forgetting a credential you already found works
somewhere else.
