---
id: linux-capabilities
domain: privesc
title: Linux privesc through capabilities
triggers:
  keywords: [capabilities, getcap, cap_setuid, privesc]
tools: [getcap]
---

## The idea
Capabilities give a binary a slice of root's powers without the full SUID bit. A
binary with the right capability can be as good as root for privesc, and these are
easy to miss because they don't show up as SUID. The skill is enumerating them and
knowing which slices matter.

## How to approach it
List files that carry capabilities. Focus on the ones that grant powers useful for
escalation — the ability to change user identity, or to read protected files.
For each, reason about how that specific power turns into a higher privilege,
often by combining the binary's own features with the capability it holds.

## Signals you're on the right track
You've found a binary with a capability that matters and you can explain how that
power becomes root.

## Pitfalls
Skipping capabilities because you only checked SUID. Seeing a capability without
knowing which ones are dangerous. Not pairing the capability with the binary's own
features.
