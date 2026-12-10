---
type: regex
target:
  source: file
  path: docs/prd/taller/brief.md
flags: ""
match: contains
---

^(?![\s\S]*B-\d{3}[^\n]*https?://)
