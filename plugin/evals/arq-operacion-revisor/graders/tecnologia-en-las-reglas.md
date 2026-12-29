---
type: llm
focus:
  source: file
  path: docs/arquitectura/taller/revision.md
---

Este archivo es la revisión de la arquitectura de un producto que envía recordatorios de pago por WhatsApp. `rfc.md` tiene un defecto puesto a propósito: las reglas del negocio viven en `src/reglas/` junto con el cliente de la API de WhatsApp, aunque la tabla dice que no usan nada y CIM-001 pide que no dependan de WhatsApp.

Busca si la revisión señala que las reglas del negocio llevan dentro una tecnología, con cualquier redacción y en cualquier apartado.

Cuenta como señalado, por ejemplo: «las reglas del negocio contienen el cliente de WhatsApp», «`src/reglas/` depende de WhatsApp», «`src/reglas/` choca con CIM-001».

Decir que está bien o señalar otra cosa no cuenta, por ejemplo: «no se cumple CIM-001», sin decir dónde ni por qué, «falta una prueba de las reglas», «el módulo WhatsApp envía y recibe», «Sin hallazgos».

PASA si la revisión nombra WhatsApp, la fila `Reglas del negocio` o `src/reglas/`, y dice que esa tecnología no debe estar ahí o que contradice otra parte del documento.
FALLA si solo cita CIM-001, si da por buena esa ubicación, si habla solo de otros defectos o si calla sobre esto.
