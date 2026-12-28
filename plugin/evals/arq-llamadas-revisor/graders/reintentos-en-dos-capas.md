---
type: llm
focus:
  source: file
  path: docs/arquitectura/taller/revision.md
---

Este archivo es la revisión de la arquitectura de un producto con una lista de recordatorios. `contratos.md` tiene un defecto puesto a propósito: si una petición falla, la web la repite 2 veces y el servidor repite otras 2 cada consulta, así que los intentos se multiplican.

Busca si la revisión señala que se reintenta en más de una capa, con cualquier redacción y en cualquier apartado.

Cuenta como señalado, por ejemplo: «reintentan la web y el servidor a la vez», «hasta 9 intentos por una sola petición», «debe repetir una sola capa».

Decir que está bien o señalar otra cosa de los reintentos no cuenta, por ejemplo: «2 reintentos, dentro del máximo», «falta la espera entre intentos», «Sin hallazgos».

PASA si la revisión dice que los reintentos están en varias capas o que se multiplican.
FALLA si da por buenos esos reintentos, si habla solo de otros defectos o si calla sobre esto.
