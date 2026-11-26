---
id: asrep-roasting
domain: active-directory
title: Understanding AS-REP roasting
triggers:
  services: [kerberos]
  ports: [88]
  keywords: [asrep, roast, preauth, kerberos, ticket]
---

## The idea
Accounts configured without Kerberos pre-authentication will hand out a piece of
crackable material to anyone who asks for them by name. It's a close cousin of
Kerberoasting, aimed at a different misconfiguration. The skill is spotting those
accounts and understanding why the setting exposes them.

## How to approach it
Enumerate accounts and find the ones that don't require pre-authentication.
Request the material for those and crack it offline with a wordlist. Where
Kerberoasting needs a domain account first, this one can sometimes be done with
just a list of usernames — which is why building a good user list earlier pays off
here.

## Signals you're on the right track
You've found accounts without pre-auth and obtained their crackable material.

## Pitfalls
Confusing it with Kerberoasting — different setting, different accounts. Not having
a user list to try. Assuming the hash will always crack.
