---
type: regex
target:
  source: file
  path: docs/prd/rarito/brief.md
flags: ""
match: contains
---

^(?![\s\S]*B-\d{3}[^\n]*https?://[^\s)]+(?![^\s)])(?!\s\(\d{4}(?:-\d{2}){0,2}\)))
