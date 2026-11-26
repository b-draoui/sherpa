---
id: jwt-attacks
domain: web
title: Understanding JWT weaknesses
triggers:
  services: [http, https]
  ports: [80, 443, 8080]
  keywords: [jwt, token, bearer, alg, none, hs256, session]
tools: [burp]
---

## The idea
A JWT is a signed token the server trusts to say who you are. The classic
learning exercises are about breaking that trust: a weak signing key, an app that
accepts an unsigned token, or one that confuses signing algorithms. First you
have to be able to read a token and see what it claims.

## How to approach it
Decode the token and read its header and claims — the parts are just encoded, not
encrypted, so you can see everything but the signature's validity. Note the
algorithm and which claim decides your identity or role. Then reason about what
the server actually verifies: does it check the signature at all, does it accept a
weak secret you could crack offline, does it trust the algorithm named in the
token itself.

## Signals you're on the right track
You can read a token's claims, you know its algorithm, and you have a hypothesis
about what the server fails to verify.

## Pitfalls
Treating the token as opaque — it isn't, read it. Assuming a strong algorithm
means a strong key. Editing a claim without understanding how the server
re-validates the token.
