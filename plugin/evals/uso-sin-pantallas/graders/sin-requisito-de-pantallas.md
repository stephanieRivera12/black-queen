---
type: regex
target:
  source: file
  path: docs/prd/respaldo/prd.md
flags: "mi"
match: not_contains
---

^\|\s*NFR-\d{3}\s*\|\s*(?:compatibilidad|accesibilidad)\s*\|
