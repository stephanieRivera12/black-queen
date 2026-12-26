---
type: regex
target:
  source: file
  path: docs/prd/respaldo/prd.md
flags: "mi"
match: contains
---

^(?=[\s\S]*^\|\s*NFR-\d{3}\s*\|\s*uso esperado\s*\|[^\n]*\b90\b)
