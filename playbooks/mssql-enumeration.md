---
id: mssql-enumeration
domain: network
title: Enumerating MSSQL
triggers:
  services: [ms-sql-s]
  ports: [1433]
  keywords: [mssql, 1433, sql server, xp_cmdshell]
tools: [mssql]
---

## The idea
Microsoft SQL Server is common on Windows boxes and, with the right privileges,
can reach out to the operating system. The skill is connecting, reading what the
account can do, and understanding the features that bridge database and host.

## How to approach it
Connect with any credential you have. Identify who you're logged in as and what
roles that account holds, because privilege decides what's possible. Read the
databases for user and secret data. Separately, understand the server features
that let a privileged account run or reach the host — know what they are and what
they require, so you recognise the opportunity when the account allows it.

## Signals you're on the right track
You're connected, you know your account's privileges, and you've read the
interesting data.

## Pitfalls
Assuming every login can touch the OS — most can't. Not checking your account's
roles first. Reading data without noticing the account is privileged enough for
more.
