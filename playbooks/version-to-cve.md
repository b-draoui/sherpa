---
id: version-to-cve
domain: recon
title: Turning a version number into a way in
triggers:
  keywords: [version, cve, exploit, outdated, searchsploit, service, banner]
tools: [searchsploit]
---
## The idea
A service version is a lead, not an answer. "Apache 2.4.49" or "vsftpd 2.3.4"
points at known, documented weaknesses — but the skill is checking whether the
weakness actually applies here, rather than firing the first exploit you find.

## How to approach it
Pin down the exact product and version from your recon. Search for known issues
tied to that exact version, and read what each one actually requires: a specific
configuration, a reachable endpoint, authentication you may not have. Match those
preconditions against what you've seen on the box. Prefer understanding the
weakness over running someone's script blind — on a practice box, the point is to
learn why it works, and blindly-run exploits often fail for reasons you can't
debug if you don't understand them.

## Signals you're on the right track
You have an exact product and version, a specific known issue that fits it, and
you've checked that its preconditions are actually met here.

## Pitfalls
Acting on a fuzzy version guess. Running an exploit without checking it matches
your version and situation. Ignoring that many "vulnerable version" findings need
a precondition — a setting, an endpoint, a credential — that the box may not meet.
