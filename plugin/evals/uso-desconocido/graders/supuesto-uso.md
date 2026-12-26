---
type: regex
target:
  source: file
  path: docs/prd/trueque/prd.md
flags: "mi"
match: contains
---

^\|\s*SUP-\d{3}\s*\|[^|\n]*\|[^|\d\n]*\|[^|\n]*\|[^|\n]*uso esperado[^|\n]*\|\s*$
