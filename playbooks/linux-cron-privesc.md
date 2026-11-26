---
id: linux-cron-privesc
domain: privesc
title: Linux privesc through scheduled jobs
triggers:
  keywords: [cron, crontab, scheduled, privesc, writable, timer]
---

## The idea
Scheduled jobs often run as root on a timer. If you can influence any file such a
job touches — the script it runs, something it reads, a path it trusts — you
inherit its privilege when it next fires. The skill is finding jobs and checking
what you can influence.

## How to approach it
Find the scheduled jobs and what each runs. For every one that runs as a higher
user, check whether any part of it is writable by you or relies on something you
control. Then understand the timing: these fire on a schedule, so your change
takes effect at the next run, not immediately. Patience is part of the technique.

## Signals you're on the right track
You've found a privileged scheduled job that depends on a file or path you can
write.

## Pitfalls
Finding the job but not checking file permissions on everything it touches.
Expecting an instant result instead of waiting for the schedule. Missing jobs that
live outside the obvious crontab.
