---
id: web-content-discovery
domain: web
title: Finding the hidden parts of a web app
triggers:
  services: [http, https, http-proxy, http-alt]
  ports: [80, 443, 8080, 8000, 8443, 8888]
  keywords: [gobuster, feroxbuster, ffuf, directory, dirb, 403, 404, robots, web]
tools: [gobuster, feroxbuster, ffuf]
---
## The idea
What you see on the front page is rarely the whole app. Admin panels, backups,
dev endpoints, and upload forms are usually there — just not linked. Content
discovery is how you find them, and it's the start of most web boxes.

## How to approach it
Read what's freely given first: `robots.txt`, the page source, comments, and the
links in the HTML. Then brute-force directories and files with a wordlist. Start
with a small common list and widen only if it comes up empty. When you find a
directory, recurse into it — hidden paths nest. Pay attention to the response
codes: 200 is content, 301/302 is a redirect worth following, 403 means
something is there but you can't reach it *yet*, which is itself a clue.

## Signals you're on the right track
You've found at least one path that isn't linked from the homepage, and you can
explain what each interesting endpoint seems to do.

## Pitfalls
Using a giant wordlist from the start and drowning in noise. Ignoring 403s — a
forbidden path often becomes reachable after you find a credential or a bypass.
Forgetting to try common file extensions the app actually uses.
