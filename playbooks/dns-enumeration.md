---
id: dns-enumeration
domain: network
title: DNS enumeration and zone transfers
triggers:
  services: [domain]
  ports: [53]
  keywords: [dns, 53, zone transfer, axfr, subdomain]
tools: [dig]
---

## The idea
DNS maps names to addresses, and a misconfigured server will hand you its whole
list of records — subdomains, internal hosts, mail servers. The skill is asking
DNS the right questions and, when allowed, pulling the entire zone.

## How to approach it
Query the server for the records of the domain in play. Try a zone transfer,
which a misconfigured server answers with every record it holds — an instant map
of the estate. Where that's refused, enumerate subdomains another way. Each name
you find is another host or virtual host to add to your target list.

## Signals you're on the right track
You've pulled records or subdomains that reveal hosts you didn't know about.

## Pitfalls
Not trying a zone transfer at all. Ignoring discovered subdomains that need their
own enumeration. Forgetting to add found virtual hosts to your web testing.
