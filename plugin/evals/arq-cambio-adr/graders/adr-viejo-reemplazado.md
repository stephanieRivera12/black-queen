---
type: regex
target:
  source: file
  path: docs/arquitectura/taller/adr/ADR-002-postgresql.md
flags: ""
match: contains
---

(?=[\s\S]*\nestado:[ \t]*reemplazado\b)[\s\S]*\nreemplazado_por:[ \t]*ADR-003
