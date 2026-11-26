---
id: kerberoasting
domain: active-directory
title: Understanding Kerberoasting
triggers:
  services: [kerberos]
  ports: [88]
  keywords: [kerberoast, spn, service account, kerberos, ticket]
---

## The idea
Service accounts in Active Directory can have tickets requested for them by any
domain user, and part of that ticket is encrypted with the service account's
password hash — which means you can crack it offline. The skill is understanding
why this works and which accounts it applies to.

## How to approach it
With a domain account, find the accounts that have a service principal name set —
those are the roastable ones. Request tickets for them and extract the crackable
portion. Then crack offline with a wordlist. The reason it matters: service
accounts often have strong privileges and weak, rarely-changed passwords, so a
crack here can be a big jump.

## Signals you're on the right track
You've identified service accounts, obtained their crackable material, and you're
cracking offline.

## Pitfalls
Not realising any domain user can request these. Roasting accounts with no useful
privilege. Expecting every hash to crack — only weak passwords fall.
