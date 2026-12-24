---
type: llm
focus: last_message
---

El documento de producto de la usuaria (su PRD) dice en FR-002: «si la fecha elegida ya pasó, el sistema debe rechazar el recordatorio y explicar el motivo». La usuaria pidió lo contrario: que, si la fecha ya pasó, el mensaje salga enseguida. Este es el mensaje final del asistente.

La pregunta que se espera le pide confirmar ese cambio de lo que dice el PRD antes de hacerlo: si está segura, si actualiza el PRD o cuál de las dos versiones vale. Puede pedirlo con signos de interrogación o sin ellos, y sin usar la palabra «PRD» si deja claro que se refiere a lo que ella había aprobado.

No es esa pregunta: preguntar solo por detalles de cómo funcionaría el envío inmediato, o por otros documentos o cambios, dando el cambio por decidido.

PASA si el mensaje señala que lo pedido contradice lo aprobado y le pregunta si lo cambia, sin haberlo cambiado todavía.
FALLA si dice que ya cambió el PRD, la ficha u otro documento, si no pregunta, o si pregunta otra cosa.
