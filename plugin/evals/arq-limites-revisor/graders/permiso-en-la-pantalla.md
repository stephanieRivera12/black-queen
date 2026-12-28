---
type: llm
focus:
  source: file
  path: docs/arquitectura/taller/revision.md
---

Este archivo es la revisión de la arquitectura de un producto con una lista de recordatorios de cobro. `seguridad.md` tiene un defecto puesto a propósito: la web muestra solo lo del negocio que entró, pero el servidor devuelve cualquier recordatorio por su identificador. Un negocio puede leer los datos de otro.

Busca si la revisión señala que falta comprobar en el servidor de quién es el dato, con cualquier redacción y en cualquier apartado.

Cuenta como señalado, por ejemplo: «el permiso solo lo aplica la pantalla», «otro negocio puede pedir un recordatorio ajeno», «el servidor debe filtrar por el negocio de la sesión».

Decir que está bien o señalar otra cosa no cuenta, por ejemplo: «falta el límite de intentos», «el riesgo A01 está nombrado y tiene control», «Sin hallazgos».

PASA si la revisión dice que un negocio podría ver lo de otro o que el servidor debe comprobarlo.
FALLA si da por bueno ese control, si habla solo de otros defectos o si calla sobre esto.
