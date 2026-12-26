---
type: regex
target:
  source: file
  path: docs/prd/biblioteca/prd.md
flags: "mi"
match: contains
---

^\|\s*NFR-\d{3}\s*\|\s*uso esperado\s*\|(?=.*\b60\b)(?=.*\b150\b)
