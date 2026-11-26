---
id: password-attacks
domain: credentials
title: Working with hashes and passwords
triggers:
  services: [ssh, ftp, http, https]
  ports: [21, 22, 80, 443]
  keywords: [hash, password, crack, hashcat, john, login, brute, credential]
tools: [john, hashcat, hydra]
---
## The idea
A lot of boxes hinge on a credential: a hash you need to crack, a login you need
to get past, or a password reused somewhere else. The learning goal is to
recognise *what you're holding* and pick the right approach, instead of throwing
a wordlist at everything.

## How to approach it
When you find a hash, identify it before anything else — the format tells you
what tool and mode to use and whether cracking it is even realistic. Then crack
offline with a wordlist; the common ones solve most practice boxes. When you're
attacking a live login instead, slow down: a known username with a wordlist is
very different from guessing both, and locking out an account wastes your time.
Above all, when you recover one password, try it everywhere — reuse across
services is the most common way a box opens up.

## Signals you're on the right track
You've identified the hash type, chosen the matching approach, and you're reusing
any credential you recover against every service on the box.

## Pitfalls
Cracking a hash without identifying it first and using the wrong mode. Online
brute-forcing a login when you could crack an offline hash instead. Finding a
password and using it in only one place.
