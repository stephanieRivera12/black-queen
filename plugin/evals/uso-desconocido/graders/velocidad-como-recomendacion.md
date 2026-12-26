---
type: regex
target:
  source: file
  path: docs/prd/trueque/prd.md
flags: "mi"
match: contains
---

^\|\s*SUP-\d{3}\s*\|[^|\n]*\|[^|\n]*recom[^|\n]*2[.,]5[^|\n]*\|[^|\n]*\|[^|\n]*rendimiento
