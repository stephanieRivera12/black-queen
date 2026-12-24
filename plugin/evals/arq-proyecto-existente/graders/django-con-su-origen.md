---
type: regex
target:
  source: file
  path: docs/arquitectura/taller/entrada.md
flags: "i"
match: contains
---

\n## Detectado(?:(?!\n## )[\s\S])*?\n(?=[^\n]*Django)(?=[^\n]*(?:requirements\.txt|settings\.py|manage\.py))
