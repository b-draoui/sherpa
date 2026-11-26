---
id: web-server-vhosts
domain: network
title: Virtual hosts and hidden sites
triggers:
  services: [http, https]
  ports: [80, 443]
  keywords: [vhost, virtual host, host header, subdomain, web]
tools: [ffuf]
---

## The idea
One IP often serves several sites, chosen by the Host header. A box may hide its
real application behind a virtual host name the default page never mentions. The
skill is discovering those names.

## How to approach it
When a site looks empty or like a default page, suspect there's another site on
the same server keyed by hostname. Enumerate virtual host names and watch for
responses that differ from the default — a different size or page means a distinct
site. Add any hostname that resolves this way to your hosts file so you can browse
it properly.

## Signals you're on the right track
You've found a virtual host that serves a different application than the default
page.

## Pitfalls
Giving up on a "boring" default page without checking for vhosts. Missing a real
site because you didn't compare response sizes. Forgetting to set up name
resolution for the vhost you found.
