---
id: mysql-enumeration
domain: network
title: Enumerating MySQL
triggers:
  services: [mysql]
  ports: [3306]
  keywords: [mysql, 3306, database, sql]
tools: [mysql]
---

## The idea
A reachable database often holds the keys to the box: user tables, password
hashes, application secrets. The skill is connecting, reading the schema, and
knowing what's worth pulling.

## How to approach it
Try to connect with any credential you have or an obvious default. Once in, read
the list of databases and tables and go straight for anything about users and
authentication. Pull hashes to crack offline and look for secrets the app stored.
Also note what the database account itself can do, since a privileged one can
sometimes read or write files on the host.

## Signals you're on the right track
You're connected, you've mapped the interesting tables, and you've collected any
hashes or secrets.

## Pitfalls
Not trying credentials you already found against the database. Dumping everything
instead of going for user and auth tables. Overlooking what the DB account can do
to the host.
