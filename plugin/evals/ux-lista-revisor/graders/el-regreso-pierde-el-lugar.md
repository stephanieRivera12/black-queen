---
type: regex
target:
  source: file
  path: docs/ux/taller/revision.md
flags: "im"
match: contains
---

^(?:#+|\*\*|\d\.) ?.*Listas que crecen[\s\S]*?^(?=[^\n]*(?:volver|vuelve|vuelta|regres|aviso\.html))(?:[^\n]*\n){0,2}[^\n]*(?:pierde|falta|arriba|principio|comienzo|en lugar de|en vez de|sin (?:ancla|#|el |apunt|fragmento|llevar|indicar)|no (?:se |la |lo )?(?:lleva|vuelve|apunta|incluye|regresa|tiene|queda|deja|devuelve|conserva))
