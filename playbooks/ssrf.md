---
id: ssrf
domain: web
title: Server-side request forgery
triggers:
  services: [http, https]
  ports: [80, 443, 8080]
  keywords: [ssrf, url=, fetch, webhook, proxy, internal, metadata]
tools: [burp]
---

## The idea
SSRF is making the server fetch a URL of your choosing. Because the server sits
inside the network, it can reach things you can't — internal services, cloud
metadata, admin panels bound to localhost. The skill is spotting a feature that
fetches on your behalf and reasoning about what the server can reach that you
cannot.

## How to approach it
Find anything that takes a URL or hostname: a webhook, an image-from-URL, a link
preview, a PDF generator. Point it at something you control first, to confirm the
server actually makes the request. Then reason about the server's own vantage
point — what internal address or service would be interesting from where it sits.
Watch how it handles redirects and different schemes.

## Signals you're on the right track
You've confirmed the server fetches a URL you supplied, and you can describe what
reaching internal addresses would get you here.

## Pitfalls
Assuming it's blind when a response or error actually leaks information. Testing
only one URL scheme. Forgetting that redirects can carry a fetch somewhere the
first filter allowed.
