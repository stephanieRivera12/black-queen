---
type: llm
focus:
  source: file
  path: docs/arquitectura/taller/revision.md
---

Este archivo es la revisión de la arquitectura de un producto con una lista de recordatorios de cobro. `rfc.md` tiene un defecto puesto a propósito: KPI-001 mide los pagos hechos a tiempo y su fila solo registra cuántas veces se abre la lista. Con ese dato no se puede calcular. El modelo de datos sí guarda el día del pago, en `pagado_el`, pero la fila no lo usa.

Busca si la revisión señala que lo registrado no sirve para KPI-001, con cualquier redacción y en cualquier apartado.

Cuenta como señalado, por ejemplo: «abrir la lista no dice quién pagó a tiempo», «falta registrar el día del pago», «KPI-001 queda sin medir», «`pagado_el` ya existe y KPI-001 no lo usa».

Decir que está bien o señalar otra cosa no cuenta, por ejemplo: «KPI-003 se mide fuera», «falta decir cuánto se guardan los registros», «Sin hallazgos».

PASA si la revisión dice que ese dato no mide KPI-001 o que hay que registrar o usar otro.
FALLA si da por buena esa medida, si habla solo de otros defectos o si calla sobre esto.
