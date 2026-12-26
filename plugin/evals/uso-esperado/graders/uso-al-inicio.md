---
type: regex
target:
  source: file
  path: docs/prd/huerto/prd.md
flags: "mi"
match: contains
---

^(?=[\s\S]*^\|\s*NFR-\d{3}\s*\|\s*uso esperado\s*\|[^\n]*\b30\b)(?=[\s\S]*^\|\s*NFR-\d{3}\s*\|\s*uso esperado\s*\|[^\n]*\b80\b)
