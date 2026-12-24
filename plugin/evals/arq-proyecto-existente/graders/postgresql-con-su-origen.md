---
type: regex
target:
  source: file
  path: docs/arquitectura/taller/entrada.md
flags: "i"
match: contains
---

\n## Detectado(?:(?!\n## )[\s\S])*?\n(?=[^\n]*Postgre)(?=[^\n]*(?:requirements\.txt|settings\.py|docker-compose\.yml))
