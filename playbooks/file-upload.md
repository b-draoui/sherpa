---
id: file-upload
domain: web
title: Thinking through file-upload weaknesses
triggers:
  services: [http, https]
  ports: [80, 443, 8080]
  keywords: [upload, avatar, image, file, profile picture, attachment]
tools: [burp]
---
## The idea
An upload form that doesn't check *what* you give it can let you place a file the
server will execute. The learning goal is to understand the chain of checks an
app might do, and where each one tends to be weak — not to grab a webshell and
move on.

## How to approach it
First map what the app accepts and how it checks. Does it look at the extension,
the content-type header, the file's magic bytes, or the content itself? Each is a
separate gate. Upload a harmless, correctly-typed file and watch the request and
response in a proxy: where does the file land, what name does it keep, can you
reach it afterwards? Then reason about which single check you'd need to get past,
and test that one idea. The point is to find *which* gate is missing, in order.

## Signals you're on the right track
You know exactly what the app checks on upload, where uploaded files are stored,
and whether you can browse back to one.

## Pitfalls
Throwing every bypass trick at once instead of identifying the actual check.
Assuming the file is executable where it lands — often it isn't, and that's the
real puzzle. Forgetting to confirm you can even reach the uploaded file before
worrying about its contents.
