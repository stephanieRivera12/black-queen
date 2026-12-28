---
type: regex
target:
  source: file
  path: docs/prd/huerto/prd.md
flags: "mi"
match: contains
---

^\|\s*SUP-\d{3}\s*\|.*\|[^|\n]*rendimiento[^|\n]*\|\s*$
