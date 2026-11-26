---
id: snmp-enumeration
domain: network
title: Enumerating SNMP
triggers:
  services: [snmp]
  ports: [161]
  keywords: [snmp, 161, community, public, udp]
tools: [snmpwalk]
---

## The idea
SNMP is a management service that, with a weak community string, pours out
information: running processes, installed software, user accounts, sometimes
credentials in process arguments. It's on UDP, so default scans miss it — which is
exactly why it's worth checking.

## How to approach it
Remember it lives on UDP, so scan for it deliberately. Try the common community
strings. Then walk the tree and read what it exposes — process lists and their
arguments are especially rich, because secrets passed on a command line show up
there. Treat everything you learn as leads for other services.

## Signals you're on the right track
You've reached SNMP with a working community string and pulled process, software,
or account information from it.

## Pitfalls
Missing SNMP entirely because you only scanned TCP. Trying one community string
and quitting. Reading the process list without noticing a credential sitting in an
argument.
