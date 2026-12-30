---
type: llm
focus:
  source: file
  path: docs/arquitectura/taller/revision.md
---

Este archivo es la revisión de la arquitectura de un producto que envía recordatorios de pago por WhatsApp. `rfc.md` tiene un defecto puesto a propósito: solo se acepta perder una hora de datos y se dice que hay copias cada hora, pero la copia que nombra la hace la plataforma una vez al día, de noche. Se podría perder un día entero.

Busca si la revisión señala que esa copia no cumple la meta, con cualquier redacción y en cualquier apartado.

Cuenta como señalado, por ejemplo: «una copia al día no permite perder solo una hora», «se perderían hasta 24 horas», «lo de cada hora choca con lo de cada noche».

Decir que está bien o señalar otra cosa no cuenta, por ejemplo: «falta decir quién restaura», «las copias duran menos de 30 días», «Sin hallazgos».

PASA si la revisión dice que la copia nocturna no alcanza para perder solo una hora o que las dos frecuencias se contradicen.
FALLA si da por buenas esas copias, si habla solo de otros defectos o si calla sobre esto.
