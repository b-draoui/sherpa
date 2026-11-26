---
id: wordpress
domain: web
title: Enumerating a WordPress site
triggers:
  services: [http, https]
  ports: [80, 443]
  keywords: [wordpress, wp-, cms, plugin, theme, wp-admin, wpscan]
tools: [wpscan]
---

## The idea
WordPress is everywhere on practice boxes, and its weaknesses are usually in the
plugins and themes, not the core. The skill is systematic enumeration: version,
users, and above all the installed add-ons, each of which is its own attack
surface.

## How to approach it
Confirm it's WordPress and find its version. Enumerate users — WordPress leaks
them in several places. Then focus on plugins and themes: list what's installed
and pin down versions, because a single outdated plugin is the usual way in. Treat
each plugin as a separate component to look up, exactly like any other versioned
service.

## Signals you're on the right track
You have the core version, a list of users, and an inventory of plugins and themes
with versions.

## Pitfalls
Attacking the core when the plugins are the soft target. Missing users that leak
through author pages or the API. Not pinning plugin versions, so you can't match
them to known issues.
