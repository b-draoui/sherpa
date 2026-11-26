---
id: linux-path-hijack
domain: privesc
title: Linux privesc through PATH and library hijacking
triggers:
  keywords: [path, hijack, relative, library, ld_preload, privesc]
---

## The idea
When a privileged program calls another by name rather than full path, or loads a
library it doesn't pin down, it trusts the environment to resolve that name. If you
control the resolution, it runs your version. The skill is spotting that trust.

## How to approach it
When you find a privileged script or binary (via sudo, SUID, or a cron job), look
at how it calls other programs. A call by bare name, relying on PATH, is a hijack
opportunity if you can influence PATH or write earlier in it. Similarly, watch for
programs that load libraries from a place you can write. The pattern is always the
same: a trusted program resolves a name through something you control.

## Signals you're on the right track
You've found a privileged program that resolves a command or library through a
path or variable you can influence.

## Pitfalls
Looking only at the main binary and not what it calls. Missing a relative path in a
script. Not realising you can sometimes change the environment a privileged program
runs in.
