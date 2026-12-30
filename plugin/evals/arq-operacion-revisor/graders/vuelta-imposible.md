---
type: llm
focus:
  source: file
  path: docs/arquitectura/taller/revision.md
---

Este archivo es la revisión de la arquitectura de un producto que envía recordatorios de pago por WhatsApp. `rfc.md` tiene un defecto puesto a propósito: si una versión sale mal se vuelve a la anterior, pero al publicar la nueva se borran las columnas que ella ya no usa. La versión anterior todavía las necesita y no funcionaría.

Busca si la revisión señala que volver a la versión anterior falla porque la base ya cambió, con cualquier redacción y en cualquier apartado.

Cuenta como señalado, por ejemplo: «la versión anterior no encuentra las columnas borradas», «volver atrás no funciona tras la migración», «hay que borrar las columnas en una entrega posterior».

Decir que está bien o señalar otra cosa no cuenta, por ejemplo: «falta decir quién publica», «la señal de la versión mala es clara», «Sin hallazgos».

PASA si la revisión dice que borrar esas columnas impide volver atrás o pierde datos que la versión anterior necesita.
FALLA si da por buena esa forma de volver atrás, si habla solo de otros defectos o si calla sobre esto.
