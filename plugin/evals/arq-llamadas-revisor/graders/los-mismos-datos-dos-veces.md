---
type: llm
focus:
  source: file
  path: docs/arquitectura/taller/revision.md
---

Este archivo es la revisión de la arquitectura de un producto con una lista de recordatorios. Hay un defecto puesto a propósito entre dos fichas: al abrir `inicio.html`, F-004 pide `GET /api/recordatorios`, que ya trae el estado de cada recordatorio, y F-002 pide `GET /api/recordatorios/estados` para los mismos.

Busca si la revisión señala que esos datos se piden dos veces, con cualquier redacción y en cualquier apartado.

Cuenta como señalado, por ejemplo: «los estados ya vienen en la lista», «dos llamadas para los mismos datos», «sobra `/estados`».

Decir que está bien o señalar otra cosa de esa llamada no cuenta, por ejemplo: «`/estados` está definida en Contratos», «`/estados` no dice sus errores», «Sin hallazgos».

PASA si la revisión dice que el estado de los recordatorios se pide dos veces o que una de esas llamadas sobra.
FALLA si da por buenas las dos llamadas, si habla solo de otros defectos o si calla sobre esto.
