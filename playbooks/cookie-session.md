---
id: cookie-session
domain: web
title: Cookies and session handling
triggers:
  services: [http, https]
  ports: [80, 443, 8080]
  keywords: [cookie, session, token, remember, jwt, flask]
tools: [burp]
---

## The idea
Sessions are how an app remembers who you are after login, and weak session
handling hands over accounts. The skill is inspecting what's in a cookie and
reasoning about how the server decides to trust it.

## How to approach it
Look at every cookie the app sets and what each seems to control. Ask what the
server uses to trust it: a random id it stores, or data signed (or not) inside the
cookie itself. If the cookie carries data, see whether it's merely encoded,
signed with a crackable secret, or truly opaque. Test whether changing a value
changes who the app thinks you are.

## Signals you're on the right track
You understand what each cookie holds and what the server verifies before trusting
it.

## Pitfalls
Assuming a long cookie is random when it's actually readable encoded data. Not
noticing a framework's signed-session format. Editing a value without knowing how
the server re-validates it.
