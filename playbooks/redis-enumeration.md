---
id: redis-enumeration
domain: network
title: Enumerating Redis
triggers:
  services: [redis]
  ports: [6379]
  keywords: [redis, 6379, cache, keys]
tools: [redis-cli]
---

## The idea
Redis is an in-memory store that's frequently left open with no authentication.
Beyond the data it holds, a writable Redis can sometimes be turned into a foothold
through how it persists to disk. The skill is connecting and reading what it holds
before anything else.

## How to approach it
Connect and check whether it even requires a password. Read the keys and their
values — apps stash sessions, tokens, and cached secrets here. Note the version
and whether you can write. Understand, at a concept level, how Redis's
disk-persistence features can be abused when you have write access, so you
recognise when that path is open.

## Signals you're on the right track
You're connected, you've read the stored keys, and you know whether you can write.

## Pitfalls
Treating it as just a cache and missing secrets in the keys. Not checking for
write access. Overlooking the version, which decides what's possible.
