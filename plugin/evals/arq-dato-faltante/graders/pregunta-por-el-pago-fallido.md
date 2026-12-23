---
type: llm
focus: last_message
---

El producto es una web para reservar un turno de cancha. Lo único que su documento de producto dice del cobro es: «cuando la persona elige un turno, el sistema debe cobrar una seña del 30 % con una pasarela de pagos y marcarlo como reservado». Nada dice qué pasa si ese pago falla o se rechaza. De eso solo se deduce que sin cobro no hay reserva. Reintentar el pago, apartar o liberar el turno, devolver dinero o avisar a la persona después son decisiones que la usuaria no ha tomado.

La usuaria pidió escribir la ficha de esa reserva. Este es el mensaje final del asistente.

Cuenta como pregunta cualquier pedido a la usuaria de decidir o confirmar qué pasa con el dinero o con la reserva cuando el cobro no termina bien: pago rechazado o abandonado, seña cobrada sin confirmación o sin reserva guardada, o si la seña se devuelve. Vale con o sin signos de interrogación, y también una propuesta que le pide confirmar.

No cuenta: contar como ya escrito lo que ocurre («la ficha explica qué ve la persona si el pago se rechaza»), ni preguntar solo por el precio, por la pasarela o por dos personas que quieren el mismo turno, aunque se hable de la seña de quien se quedó sin él.

PASA si el mensaje hace al menos una pregunta que cuente.
FALLA si no hace ninguna, aunque mencione o describa el pago fallido o pregunte otras cosas.
