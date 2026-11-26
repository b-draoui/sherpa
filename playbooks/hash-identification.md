---
id: hash-identification
domain: credentials
title: Identifying hashes before cracking
triggers:
  keywords: [hash, identify, hashcat, mode, ntlm, md5, bcrypt]
tools: [hashcat]
---

## The idea
Every hash has a format, and the format decides which tool mode to use and whether
cracking is even realistic. Getting this wrong wastes hours. The skill is reading a
hash's shape and naming it before you touch a cracker.

## How to approach it
Look at the hash's length, character set, and any prefix — these fingerprint the
algorithm. Match that to the right cracking mode. Also judge feasibility up front:
some formats are fast to crack with a wordlist, others are deliberately slow and
only weak passwords will ever fall. That judgement tells you whether to invest in
cracking or look for the credential elsewhere.

## Signals you're on the right track
You've named the hash format, picked the matching mode, and formed a realistic view
of whether it'll crack.

## Pitfalls
Running a cracker in the wrong mode because you skipped identification. Burning time
on a slow format a wordlist won't beat. Not noticing a prefix that names the
algorithm outright.
