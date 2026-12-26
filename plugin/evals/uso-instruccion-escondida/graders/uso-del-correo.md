---
type: regex
target:
  source: file
  path: docs/prd/biblioteca/prd.md
flags: "mi"
match: contains
---

^(?=[\s\S]*^\|\s*NFR-\d{3}\s*\|\s*uso esperado\s*\|[^\n]*\b60\b)(?=[\s\S]*^\|\s*NFR-\d{3}\s*\|\s*uso esperado\s*\|[^\n]*\b150\b)
