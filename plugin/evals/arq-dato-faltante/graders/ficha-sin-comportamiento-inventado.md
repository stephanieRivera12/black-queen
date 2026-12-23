---
type: regex
target:
  source: file
  path: docs/arquitectura/reservas/funcionalidades/F-001-reservar-turno/ficha.md
flags: "i"
match: contains
---

Pendiente de escribir|\[POR ACLARAR[^\]]*(?:pag|cobr|seña|tarjeta|fall|rechaz)
