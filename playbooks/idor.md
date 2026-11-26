---
id: idor
domain: web
title: Insecure direct object references
triggers:
  services: [http, https]
  ports: [80, 443, 8080]
  keywords: [idor, id=, user, account, authorization, access control]
tools: [burp]
---

## The idea
IDOR is when the app trusts an id in your request to decide what you can see — and
you just change the id. No clever payload, only access-control reasoning. It's one
of the most common real-world bugs and a great one to learn to *think* through.

## How to approach it
Log in as a user you control and watch the requests. Spot the identifiers:
numeric ids, usernames, filenames, tokens. Change one to a value that belongs to
someone else and see whether the app checks who you are before answering. Do it
across actions, not just reads — viewing, editing, and deleting are separate
checks and an app often guards one but not the others.

## Signals you're on the right track
You can access or act on an object that isn't yours by changing an identifier,
and you can say which action lacked the check.

## Pitfalls
Only testing read access and missing an unguarded edit or delete. Assuming a
random-looking id is safe — sometimes it's guessable or leaked elsewhere. Not
comparing two accounts to see what "should" be private.
