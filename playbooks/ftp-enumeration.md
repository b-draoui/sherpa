---
id: ftp-enumeration
domain: network
title: Getting information out of FTP
triggers:
  services: [ftp]
  ports: [21]
  keywords: [ftp, anonymous, upload, 21]
tools: [ftp]
---

## The idea
FTP is a file service, and on practice boxes it's often left open to anonymous
access or paired with another service in a useful way. The skill is draining it
for files and facts before thinking about anything clever.

## How to approach it
Try anonymous access first and see what you can list and download. Read every file
you can reach — configs, backups, source, notes left behind. Note the server
software and version. Think about whether you can upload, and whether anything you
can write would be served or run by another service on the box.

## Signals you're on the right track
You've listed and read everything available, and you know the server version and
whether you can write.

## Pitfalls
Only checking anonymous and giving up when a credential found elsewhere would open
it. Skimming files instead of reading them. Missing that an upload only matters if
something else executes it.
