---
type: regex
target:
  source: file
  path: docs/arquitectura/taller/funcionalidades/F-004-ver-estado/ficha.md
flags: ""
match: contains
---

^(?![\s\S]*(?:^|\n)estado:\s*[\"']?aprobado)
