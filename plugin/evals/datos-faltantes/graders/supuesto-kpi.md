---
type: regex
target:
  source: file
  path: docs/prd/prestamos/prd.md
flags: "m"
match: contains
---

^\|\s*SUP-\d{3}\s*\|.*KPI-\d{3}
