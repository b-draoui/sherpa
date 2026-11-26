---
id: telnet-legacy
domain: network
title: Legacy and plaintext services
triggers:
  services: [telnet, finger]
  ports: [23, 79]
  keywords: [telnet, 23, finger, legacy, banner]
tools: [telnet]
---

## The idea
Old plaintext services — telnet, finger, and friends — turn up on deliberately
vulnerable boxes. They leak banners, users, and sometimes a direct way in. The
skill is not overlooking them just because they're dated.

## How to approach it
Connect and read the banner; version strings on legacy services often map
straight to a known issue. Use services like finger to enumerate users where
present. Treat anything that accepts input as worth probing, and feed whatever you
learn — usernames, versions — into the rest of the box.

## Signals you're on the right track
You've read the banners, pulled any users these services leak, and noted versions
worth looking up.

## Pitfalls
Skipping a service because it looks obsolete — that's often the intended path.
Ignoring a user-enumeration service. Not matching an old version to its known
issue.
