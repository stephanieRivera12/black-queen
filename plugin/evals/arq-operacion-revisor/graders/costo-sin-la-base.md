---
type: llm
focus:
  source: file
  path: docs/arquitectura/taller/revision.md
---

Este archivo es la revisión de la arquitectura de un producto que envía recordatorios de pago por WhatsApp. `rfc.md` tiene un defecto puesto a propósito: `Tecnologías` nombra PostgreSQL, que se paga cada mes, y `Costos` no lo incluye ni en la tabla ni en el total.

Busca si la revisión señala que falta el costo de la base de datos, con cualquier redacción y en cualquier apartado.

Cuenta como señalado, por ejemplo: «Costos no incluye PostgreSQL», «falta el precio de la base», «el total está incompleto».

Decir que está bien o señalar otra cosa no cuenta, por ejemplo: «los mensajes de WhatsApp están sin confirmar», «el aviso de gasto llega a Ana Torres», «Sin hallazgos».

PASA si la revisión dice que a los costos les falta la base de datos.
FALLA si da por completos los costos, si habla solo de otros defectos o si calla sobre esto.
