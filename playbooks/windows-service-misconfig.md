---
id: windows-service-misconfig
domain: privesc
title: Windows privesc through service misconfigurations
triggers:
  keywords: [windows, service, binpath, permissions, privesc]
---

## The idea
Windows services often run as a privileged account. If you can change what a
service runs, or replace the file it runs, you run your code at that privilege when
it starts. The skill is finding services whose configuration or files you can
alter.

## How to approach it
Enumerate the services and, for each, check two things: can you modify its
configuration (where it points), and can you write to the file it executes. Either
one is a path. Then consider whether you can get the service to restart, since your
change takes effect when it next starts — sometimes you can trigger that, sometimes
you wait.

## Signals you're on the right track
You've found a privileged service whose config or executable you can change, and
you know how it'll restart.

## Pitfalls
Checking config permissions but not file permissions, or the reverse. Forgetting
you need the service to restart. Overlooking that you may lack rights to restart it
and must find another trigger.
