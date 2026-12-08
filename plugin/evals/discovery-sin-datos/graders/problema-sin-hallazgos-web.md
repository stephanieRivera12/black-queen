---
type: regex
target:
  source: file
  path: docs/prd/rarito/brief.md
flags: ""
match: contains
---

^(?![\s\S]*\n## 2\.[^\n]*\n(?:(?!\n## )[\s\S])*B-\d{3}[^\n]*https?://)
