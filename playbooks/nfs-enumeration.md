---
id: nfs-enumeration
domain: network
title: Enumerating NFS shares
triggers:
  services: [nfs, rpcbind]
  ports: [2049, 111]
  keywords: [nfs, mount, showmount, 2049, share]
tools: [showmount]
---

## The idea
NFS exports let you mount remote directories. Misconfigured, they hand you files
and sometimes a path to privilege escalation through how file ownership is
mapped. The skill is listing exports and reasoning about what mounting them gives
you.

## How to approach it
List the exported shares and mount the ones you can. Read what's inside. Beyond
reading, think about ownership: NFS can trust the client's idea of who a user is,
which sometimes lets a file you place be owned or run as someone more privileged.
Keep the two questions apart — what can I read, and does the export's trust model
hand me more.

## Signals you're on the right track
You've mounted an export and read it, and you understand how it maps user
ownership.

## Pitfalls
Only reading files and missing the ownership-mapping angle. Not checking which
exports allow your host. Forgetting that a readable share may hold keys or configs
for other services.
