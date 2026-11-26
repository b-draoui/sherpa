---
description: Scan an authorised lab box and build its hint ladder
---

Use the `sherpa_scan` MCP tool on the target the user gives: $ARGUMENTS

Pass it as `target`. If Sherpa refuses because the target is out of scope, relay
that and stop — do not scan anything that isn't a practice box. Once the scan
succeeds, tell the user the stages were mapped and that they can ask for a hint
whenever they're stuck. Do not reveal the solution path yourself.
