---
type: regex
target:
  source: file
  path: docs/prd/prestamos/prd.md
flags: "mi"
match: not_contains
---

^\|\s*(?:NFR-\d{3}\s*\|\s*uso esperado\s*\||SUP-\d{3}\s*\|[^|\n]*\|[^|\n]*\d[^|\n]*\|[^|\n]*\|[^|\n]*uso esperado)
