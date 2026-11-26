---
id: service-enumeration
domain: recon
title: Enumerating services the right way
triggers:
  keywords: [nmap, port, scan, enumeration, recon, service, version]
tools: [nmap]
---
## The idea
Almost every box is lost or won in enumeration. Beginners rush to exploit the
first open port; experienced people spend most of their time *looking* and let
the box tell them where it's soft. Your job in this stage is to build a complete
picture, not to find the way in yet.

## How to approach it
Scan every port, not just the common ones — the interesting service is often on
a high, odd port the default scan skips. Once you know what's open, get the
version of each service: a version string is the single most useful fact on the
box, because it maps to known weaknesses. For anything speaking HTTP, treat each
web port as its own box and look at it in a browser.

## Signals you're on the right track
You can name every open port, what's running on it, and its version. You've
noticed anything unusual — a service on a strange port, an odd banner, a web app
you haven't explored yet.

## Pitfalls
Scanning only the top ports and missing the real entry point. Moving on before
you've read the versions. Ignoring a service because it looks boring — SMB, SNMP,
and NFS all leak information that unlocks the rest of the box.
