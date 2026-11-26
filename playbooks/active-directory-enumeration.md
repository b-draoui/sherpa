---
id: active-directory-enumeration
domain: active-directory
title: First steps enumerating Active Directory
triggers:
  services: [ldap, kerberos]
  ports: [389, 88]
  keywords: [active directory, ad, domain, ldap, kerberos, bloodhound]
tools: [bloodhound]
---

## The idea
Active Directory is a web of users, groups, computers, and the permissions between
them. You rarely attack it head-on; you map it and look for a path from where you
are to where you want to be. The skill is building that map.

## How to approach it
With any domain foothold — even a low-privileged account — enumerate users,
groups, computers, and the relationships among them. The goal is a graph: who can
act on whom, which accounts have special properties, where privileged access
concentrates. Tools can collect and visualise this. Read the map for the shortest
chain of abusable relationships from your position toward a privileged one.

## Signals you're on the right track
You have a picture of the domain's accounts and the relationships between them, and
you can point at a promising chain.

## Pitfalls
Attacking individual accounts without the relationship map. Collecting data but not
reading it for paths. Assuming you need high privilege to start — a basic account
is enough to enumerate.
