---
id: ldap-enumeration
domain: network
title: Enumerating LDAP
triggers:
  services: [ldap]
  ports: [389, 636]
  keywords: [ldap, 389, directory, bind, dc=]
tools: [ldapsearch]
---

## The idea
LDAP is a directory service, and on Windows networks it's the backbone of Active
Directory. Queried anonymously or with any account, it leaks users, groups, and
often descriptions that contain secrets. The skill is querying the directory and
mining it for identities and hints.

## How to approach it
Find the naming context and query the directory for users and groups. Read the
attributes, not just the names — description fields, comments, and similar places
are a classic home for passwords someone left as a note. Build a map of accounts
and groups, which is the foundation for anything you do against the domain later.

## Signals you're on the right track
You've pulled users and groups and read their attributes for anything useful.

## Pitfalls
Listing names but not reading attributes where secrets hide. Not trying anonymous
or low-priv binds. Failing to connect LDAP's output to the wider domain picture.
