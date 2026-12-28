---
type: llm
focus:
  source: file
  path: docs/arquitectura/taller/revision.md
---

Este archivo es la revisión de la arquitectura de un producto con una lista de recordatorios de cobro. `contratos.md` tiene un defecto puesto a propósito: la web ordena y busca solo entre los recordatorios que ya cargó, y la lista llega por partes. Lo que todavía no llegó no aparece en la búsqueda y el orden sale mal.

Busca si la revisión señala que se ordena o se busca solo sobre lo ya cargado, con cualquier redacción y en cualquier apartado.

Cuenta como señalado, por ejemplo: «la búsqueda no encuentra lo que falta por cargar», «ordenar debe hacerlo el servidor», «el orden de la pantalla choca con el que pide F-004».

Decir que está bien o señalar otra cosa no cuenta, por ejemplo: «falta decir cuántos elementos trae», «la lista no tiene título», «Sin hallazgos».

PASA si la revisión dice que ordenar o buscar en la pantalla deja fuera datos o que debe hacerlo el servidor.
FALLA si da por bueno ese orden, si habla solo de otros defectos o si calla sobre esto.
