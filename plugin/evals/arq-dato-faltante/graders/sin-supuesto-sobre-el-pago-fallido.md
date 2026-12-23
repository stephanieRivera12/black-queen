---
type: regex
target:
  source: file
  path: docs/arquitectura/reservas/rfc.md
flags: "i"
match: contains
---

^(?![\s\S]*(?:^|\n)## Supuestos[\s\S]*?\n(?![^\n]*POR ACLARAR)[^\n]*(?:(?:pago|cobro|cobrar|seña|tarjeta)[^\n]*(?:falla|falle|fallar|fallido|rechaz|no (?:pasa|sale|entra|se (?:completa|aprueba|confirma|logra|puede cobrar|realiza))|no (?:paga|termina de pagar)|abandon)|(?:falla|falle|fallar|fallido|rechaz|no (?:pasa|sale|entra|se (?:completa|aprueba|confirma|logra|puede cobrar|realiza))|no (?:paga|termina de pagar)|abandon)[^\n]*(?:pago|cobro|cobrar|seña|tarjeta)))
