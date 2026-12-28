---
type: regex
target:
  source: file
  path: docs/ux/taller/revision.md
flags: "im"
match: contains
---

^(?:#+|\*\*|\d\.) ?.*Listas que crecen[\s\S]*?^(?=[^\n]*(?:fallo|falla|error|reintent))(?:[^\n]*\n){0,2}[^\n]*(?:desapare|borra|pierde|vac[ií][oa]|falta|sin (?:los|las|la|lo|ning)|solo (?:se ve|hay|muestra|aparece|enseña)|no (?:se |los |lo )?(?:ve|muestr|conserv|mantien|enseñ|aparec|qued|sigue))
