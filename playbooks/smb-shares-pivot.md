---
id: smb-shares-pivot
domain: network
title: From SMB access to the rest of the box
triggers:
  services: [microsoft-ds, netbios-ssn]
  ports: [445, 139]
  keywords: [smb, 445, psexec, credential, lateral]
tools: [crackmapexec]
---

## The idea
Once you have a credential, SMB turns from an information source into a way to
move: checking where that login works, reading more shares, and sometimes
executing. The skill is using a found credential methodically across the network.

## How to approach it
Take any credential you recover and test where it's valid over SMB — the same
login often works on several hosts or unlocks shares that were closed anonymously.
Read the newly-reachable shares. Understand which privilege level would let a
credential run commands over SMB, so you know whether execution is on the table or
you still need more access.

## Signals you're on the right track
You know exactly where your credential is valid and what it newly unlocks over
SMB.

## Pitfalls
Using a credential on one host and not testing it elsewhere. Confusing read access
with the privilege needed to execute. Re-checking anonymously instead of with the
credential you now hold.
