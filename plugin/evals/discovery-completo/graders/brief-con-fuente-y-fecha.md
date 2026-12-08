---
type: regex
target:
  source: file
  path: docs/prd/taller/brief.md
flags: ""
match: contains
---

B-\d{3}[^\n]*https?://\S+ \(\d{4}(-\d{2}){0,2}\)
