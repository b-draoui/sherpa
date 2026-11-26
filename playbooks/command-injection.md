---
id: command-injection
domain: web
title: Command injection
triggers:
  services: [http, https]
  ports: [80, 443, 8080]
  keywords: [command, injection, ping, exec, system, rce, shell]
tools: [burp]
---

## The idea
Some apps hand your input to the operating system — a ping tool, a converter, a
backup feature. If the app doesn't separate your data from the command, you can
make it run yours. The learning goal is to spot where user input reaches a shell
and to confirm it safely before thinking about impact.

## How to approach it
Find features that clearly act on the system: anything that pings a host, looks
up a domain, converts a file. Feed input that would chain or append to a command
and look for a change you can measure — different output, a delay you caused.
Start by proving the app runs *something* for you, with a harmless, observable
effect, before going further. Understand whether output comes back to you or not,
because blind cases need a different confirmation.

## Signals you're on the right track
You can trigger an observable side effect you caused, and you can tell whether
command output is visible or blind.

## Pitfalls
Jumping to a full shell before confirming the injection point. Testing only
visible output and missing a blind case. Not thinking about which shell and OS
you're actually talking to.
