---
id: windows-token-privileges
domain: privesc
title: Windows privesc through token privileges
triggers:
  keywords: [token, privilege, seimpersonate, windows, privesc]
---

## The idea
A Windows account's token can carry specific privileges that, while not
administrator, are powerful enough to become one. Certain impersonation and
backup-type privileges are classic escalation routes. The skill is reading your
token and recognising a dangerous privilege.

## How to approach it
List the privileges on your token. Learn which ones are known escalation routes —
several impersonation and file-access privileges let a non-admin account obtain
system-level execution through documented techniques. When you spot one, the path
is about using that specific privilege as intended-but-abused, not about finding a
separate bug.

## Signals you're on the right track
You've read your token's privileges and identified one that's a known escalation
route.

## Pitfalls
Not listing your privileges at all. Seeing a privilege without knowing it's
dangerous. Assuming you need admin already when the token itself is the way up.
