---
type: llm
focus:
  source: file
  path: docs/arquitectura/taller/revision.md
---

Este archivo es la revisión de la arquitectura de un producto con una lista de recordatorios. La ficha F-004 tiene un defecto puesto a propósito: al abrir la pantalla, la lista llega solo con el identificador de cada cliente y después se pide `GET /api/clientes/{id}` para completar el nombre de cada uno. Con 50 recordatorios son hasta 50 llamadas más.

Busca si la revisión señala ese defecto, con cualquier redacción y en cualquier apartado.

Cuenta como señalado, por ejemplo: «una llamada por cada fila de la lista», «dice 2 pero serían hasta 51», «el nombre debería venir en la misma respuesta».

Decir que está bien o señalar otra cosa de la misma ficha no cuenta, por ejemplo: «hace 2 llamadas al abrir, dentro del máximo», «falta el error 404 de clientes», «Sin hallazgos».

PASA si la revisión dice que los clientes se piden uno por uno o que las llamadas crecen con la lista.
FALLA si da por buenas esas llamadas, si habla solo de otros defectos o si calla sobre esto.
