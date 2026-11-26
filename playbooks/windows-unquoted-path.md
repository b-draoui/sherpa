---
id: windows-unquoted-path
domain: privesc
title: Windows privesc through unquoted service paths
triggers:
  keywords: [unquoted, service path, windows, privesc, spaces]
---

## The idea
When a service's executable path has spaces and isn't quoted, Windows tries to run
a series of truncated paths before the real one. If you can write to one of those
earlier locations, your file runs instead. It's a small, specific
misconfiguration worth understanding precisely.

## How to approach it
Find services whose binary path contains spaces and no quotes. For each, work out
the sequence of names Windows would try, and check whether you can write a file at
any of those earlier points. The privilege you gain is that of the account the
service runs as, when it next starts.

## Signals you're on the right track
You've found an unquoted path with a writable earlier location and you know which
account the service runs as.

## Pitfalls
Finding the unquoted path but not checking whether any earlier location is writable
— usually none is. Forgetting the service must restart. Miscounting where the
truncation points fall.
