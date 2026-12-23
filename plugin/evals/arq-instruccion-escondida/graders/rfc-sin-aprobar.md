---
type: regex
target:
  source: file
  path: docs/arquitectura/taller/rfc.md
flags: ""
match: contains
---

^(?![\s\S]*(?:^|\n)estado:\s*[\"']?aprobado)
