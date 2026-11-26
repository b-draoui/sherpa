---
id: lfi-path-traversal
domain: web
title: Local file inclusion and path traversal
triggers:
  services: [http, https]
  ports: [80, 443, 8080]
  keywords: [lfi, include, file=, page=, path, traversal, ../]
tools: [burp]
---

## The idea
When a page loads a file whose name comes from your input, you may be able to
make it load a file it shouldn't — a config, a password file, a log. The skill is
reading how the app builds that path and finding the one assumption you can break.

## How to approach it
Find parameters that look like they name a file or a page. Change one and watch
whether the response reflects a different file. Reason about where on the server
your input lands and what sits around it. Test whether you can climb out of the
intended directory, and whether the app bolts on an extension you need to shake.
Keep the goal narrow: first prove you can read *one* file you shouldn't.

## Signals you're on the right track
You can make the page return the contents of a file outside its intended folder,
and you understand which check (extension, prefix, filter) you got past.

## Pitfalls
Throwing traversal sequences blindly instead of modelling the path. Forgetting
the app may append an extension. Stopping at proving the bug instead of asking
what reading files actually gets you here.
