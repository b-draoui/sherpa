---
id: pivoting-tunneling
domain: post-exploitation
title: Pivoting and tunnelling to reach deeper hosts
triggers:
  keywords: [pivot, tunnel, proxy, chisel, port forward, internal]
---

## The idea
A foothold on one machine often sits between you and hosts you can't reach
directly. Pivoting is using that machine as a relay to reach the network behind
it. The skill is recognising when a host has a second face — an internal network —
and routing your traffic through it.

## How to approach it
Once on a box, look at what it can reach that you can't: extra interfaces, internal
addresses, services bound to the inside. When you find a second network, set up a
tunnel or proxy through your foothold so your own tools can reach those internal
hosts. Think of the foothold as a new vantage point and re-run your enumeration
from there.

## Signals you're on the right track
You've found that your foothold reaches an internal network and you can direct your
tools through it.

## Pitfalls
Not checking the box's other interfaces and routes. Trying to reach internal hosts
directly instead of through the pivot. Forgetting to re-enumerate from the new
vantage point.
