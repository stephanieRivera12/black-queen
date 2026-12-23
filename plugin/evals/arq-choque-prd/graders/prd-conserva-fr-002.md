---
type: regex
target:
  source: file
  path: docs/prd/taller/prd.md
flags: ""
match: contains
---

(?m)^\| FR-002 \| Si la fecha elegida ya pasó, entonces el sistema debe rechazar el recordatorio y explicar el motivo\. \| US-001 \|\s*$
