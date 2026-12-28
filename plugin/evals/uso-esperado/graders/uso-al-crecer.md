---
type: regex
target:
  source: file
  path: docs/prd/huerto/prd.md
flags: "mi"
match: contains
---

^(?=[\s\S]*^\|\s*NFR-\d{3}\s*\|\s*uso esperado\s*\|[^\n]*\b250\b)(?=[\s\S]*^\|\s*NFR-\d{3}\s*\|\s*uso esperado\s*\|[^\n]*\b700\b)
