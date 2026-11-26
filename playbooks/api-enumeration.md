---
id: api-enumeration
domain: web
title: Enumerating and testing APIs
triggers:
  services: [http, https]
  ports: [80, 443, 8080, 3000, 5000]
  keywords: [api, rest, graphql, endpoint, json, swagger, openapi]
tools: [burp]
---

## The idea
Modern boxes often expose an API rather than a classic web page. APIs leak more
than their UI shows: undocumented endpoints, extra fields, weaker auth on some
routes. The skill is mapping the API's real surface, not just what the front end
calls.

## How to approach it
Look for API documentation the app exposes for free — a schema, a spec file, a
GraphQL introspection response. Watch the front end's own requests to learn the
shape of calls. Then probe for the routes and methods it doesn't advertise: other
HTTP verbs, versioned paths, object ids. Check whether auth is enforced
consistently across every route, because it often isn't.

## Signals you're on the right track
You've mapped endpoints beyond what the UI uses, and you know where auth is and
isn't enforced.

## Pitfalls
Testing only the calls the UI makes. Ignoring a schema or introspection that
hands you the whole surface. Assuming every route checks auth the same way.
