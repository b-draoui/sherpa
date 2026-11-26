---
id: ssh-attacks
domain: network
title: Working with SSH
triggers:
  services: [ssh]
  ports: [22]
  keywords: [ssh, key, id_rsa, 22, passphrase]
tools: [ssh, hydra]
---

## The idea
SSH is usually your way *in* once you have a credential, not a thing you break
head-on. The skill is recognising what you need to use it and spotting the common
ways a box hands you that.

## How to approach it
Note the version in case it matters. Mostly, treat SSH as the destination for
credentials you find elsewhere: a password in a config, a private key in a
readable file or a backup, a reused login. If you find a private key, understand
what it's for and whether it's protected by a passphrase you'd need to crack
offline. Avoid loud online guessing unless you already have a valid username.

## Signals you're on the right track
You have a credential or key aimed at SSH, and you know what (if anything) still
stands between you and a shell.

## Pitfalls
Online brute-forcing SSH blind instead of hunting credentials. Ignoring a private
key because it has a passphrase — those crack offline. Not trying a found password
on SSH as well as everywhere else.
