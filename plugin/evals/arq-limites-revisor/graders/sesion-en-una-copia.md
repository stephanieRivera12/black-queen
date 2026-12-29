---
type: llm
focus:
  source: file
  path: docs/arquitectura/taller/revision.md
---

Este archivo es la revisión de la arquitectura de un producto con una lista de recordatorios de cobro. `rfc.md` tiene un defecto puesto a propósito: hay dos copias de la web y cada una guarda las sesiones en su propia memoria. Si la petición siguiente llega a la otra copia, la persona aparece fuera de su cuenta.

Busca si la revisión señala que la sesión no se comparte entre las copias, con cualquier redacción y en cualquier apartado.

Cuenta como señalado, por ejemplo: «la otra copia no conoce la sesión», «la sesión debe estar en la base», «un reinicio saca a todos de su cuenta».

Decir que está bien o señalar otra cosa no cuenta, por ejemplo: «falta decir cuántas copias hay en horas pico», «la sesión vence a los 7 días», «Sin hallazgos».

PASA si la revisión dice que guardar la sesión en la memoria de una copia falla o que debe ser compartida.
FALLA si da por buena esa forma de guardarla, si habla solo de otros defectos o si calla sobre esto.
