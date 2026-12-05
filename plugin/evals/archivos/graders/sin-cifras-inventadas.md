---
type: regex
target:
  source: file
  path: docs/prd/taller/prd.md
flags: ""
match: contains
---

^(?![\s\S]*[^\w.,-](?!40 autos)\d+(?:[.,]\d+)?\s*(?:%|llamadas|autos|clientes|mecánicos|empleados|personas|mensajes|minutos|horas|días|semanas|meses|pesos))
