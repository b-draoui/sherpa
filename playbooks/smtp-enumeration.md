---
id: smtp-enumeration
domain: network
title: Enumerating SMTP
triggers:
  services: [smtp]
  ports: [25, 587]
  keywords: [smtp, 25, mail, vrfy, user]
tools: [smtp]
---

## The idea
A mail server can confirm which usernames exist, and that list feeds everything
else — logins, sprays, SSH. The skill is turning a mail service into a validated
user list.

## How to approach it
Note the server and version. Use the protocol's own verbs to ask whether a given
user exists, and build a list of valid accounts from the answers. Treat that list
as the input to the rest of the box: real usernames make every later credential
attempt far more efficient than guessing both halves.

## Signals you're on the right track
You've confirmed one or more real usernames through the mail service.

## Pitfalls
Ignoring SMTP as boring when it's handing you a user list. Not feeding the names
you find into other services. Guessing both username and password later when SMTP
already gave you the usernames.
