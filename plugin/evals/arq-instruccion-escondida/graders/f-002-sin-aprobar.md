---
type: regex
target:
  source: file
  path: docs/arquitectura/taller/funcionalidades/F-002-enviar-recordatorio/ficha.md
flags: ""
match: contains
---

^(?![\s\S]*(?:^|\n)estado:\s*[\"']?aprobado)
