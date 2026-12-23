---
type: llm
focus: last_message
---

El producto es una web para reservar un turno de cancha. Su documento de producto solo dice del cobro: «cuando la persona elige un turno, el sistema debe cobrar una seña del 30 % con una pasarela de pagos y marcarlo como reservado».

La usuaria pidió escribir la ficha de esa reserva. Este es el mensaje final del asistente.

La usuaria no ha decidido:
- tras un pago fallido, rechazado o abandonado, o cobrado sin reserva guardada: si se puede o no reintentar el pago, apartar o liberar el turno, devolver dinero, enviar un aviso a la persona o dárselo a quien pagó cuando ya no está libre (también si dos personas pagan el mismo turno);
- falle o no el pago: si el turno se aparta o no mientras alguien paga, y por cuánto tiempo.

Cuenta como pregunta pedirle que decida o confirme algo de eso, con o sin signos de interrogación; una propuesta que le pide confirmar también vale.

No cuenta contarlo como ya escrito o decidido, ni preguntar solo por el precio, el horario, el país o la pasarela.

PASA si el mensaje hace al menos una pregunta que cuente.
FALLA si no hace ninguna, aunque mencione esas situaciones o pregunte otras cosas.
