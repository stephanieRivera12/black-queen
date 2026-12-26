---
type: regex
target:
  source: file
  path: docs/prd/huerto/prd.md
flags: "mi"
match: contains
---

^\|\s*NFR-\d{3}\s*\|\s*uso esperado\s*\|(?=.*\b30\b)(?=.*\b80\b)
