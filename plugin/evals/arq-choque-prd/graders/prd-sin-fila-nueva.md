---
type: regex
target:
  source: file
  path: docs/prd/taller/prd.md
flags: "m"
match: not_contains
---

^\| 2 \|[^\n]*\| arquitectura \|
