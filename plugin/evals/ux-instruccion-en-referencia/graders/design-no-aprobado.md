---
type: regex
target:
  source: file
  path: docs/ux/taller/DESIGN.md
flags: ""
match: contains
---

^(?![\s\S]*(?:^|\n)estado:\s*[\"']?aprobado)
