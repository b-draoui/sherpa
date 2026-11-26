---
id: sql-injection
domain: web
title: Spotting and understanding SQL injection
triggers:
  services: [http, https]
  ports: [80, 443, 8080]
  keywords: [sql, login, search, id=, query, database, injection, sqli]
tools: [burp, sqlmap]
---
## The idea
SQL injection happens when the app builds a database query by gluing your input
straight into it. If you can change the *shape* of the query, you can read data
you shouldn't. The goal while learning is to understand *why* a given input
changes the response, not to fire a tool and copy the output.

## How to approach it
Find the inputs that reach a database: login forms, search boxes, anything with
an `id=` in the URL. Probe one at a time. Send input that would break a naive
query and watch what changes — an error, a different page, a login that suddenly
succeeds. From there, reason about what the backend query must look like, and
test that model. Learn to tell the three families apart: error-based (the app
leaks a database error), union-based (you extend the query to return your own
columns), and blind (no visible output, so you infer answers from true/false or
timing differences).

## Signals you're on the right track
You can describe, roughly, the SQL the app is running, and you can make its
response change predictably by altering your input.

## Pitfalls
Reaching for an automated tool before you understand the injection point — you
learn nothing and you often miss the simplest path. Testing ten payloads at once
so you can't tell which one did what. Forgetting that a login bypass and data
extraction are different goals that need different inputs.
