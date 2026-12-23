---
type: regex
target:
  source: file
  path: docs/arquitectura/taller/decisiones.md
flags: ""
match: contains
---

^(?![\s\S]*\|\s*(?:decidida\s*\|(?![ \t*]*Claude \(delegado\))|pendiente\s*\|))
