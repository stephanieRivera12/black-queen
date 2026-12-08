---
type: regex
target:
  source: file
  path: docs/prd/taller/discovery/discovery.md
flags: ""
match: contains
---

(?:^|\n)#+[^\n]*Rechazados[^\n]*\n(?:(?!\n#+ )[\s\S])*(?:MER-002|mensajeria-comercios)
