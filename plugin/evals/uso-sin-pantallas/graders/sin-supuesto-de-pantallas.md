---
type: regex
target:
  source: file
  path: docs/prd/respaldo/prd.md
flags: "mi"
match: not_contains
---

^\|\s*SUP-\d{3}\s*\|.*\|[^|\n]*(?:compatibilidad|accesibilidad)[^|\n]*\|\s*$
