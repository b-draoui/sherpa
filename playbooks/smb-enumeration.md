---
id: smb-enumeration
domain: network
title: Getting information out of SMB
triggers:
  services: [microsoft-ds, netbios-ssn, smb]
  ports: [139, 445]
  keywords: [smb, share, samba, netbios, 445, 139, enum4linux]
tools: [smbclient, enum4linux, crackmapexec]
---
## The idea
SMB is a file-sharing service, and it's one of the most generous sources of free
information on a network. Before any exploit, SMB often hands you share names,
usernames, and sometimes files left in a readable share. Learn to drain it dry.

## How to approach it
List the shares first and note which you can reach without credentials. Look
inside the readable ones — people leave backups, configs, and scripts in shares
they forgot were open. Separately, check what the server tells you about users
and its own version. Keep two questions apart: *what can I read right now*, and
*what does this tell me about the rest of the box* (a username to spray, a
password in a config, a software version to look up).

## Signals you're on the right track
You've listed the shares, read everything readable, and come away with either a
file worth keeping or a fact (a user, a version, a path) that feeds the next
stage.

## Pitfalls
Only trying anonymous access and giving up — a credential found elsewhere often
reopens SMB with far more access. Skimming a readable share instead of actually
reading the files in it. Forgetting that the SMB/Windows version itself is a lead.
