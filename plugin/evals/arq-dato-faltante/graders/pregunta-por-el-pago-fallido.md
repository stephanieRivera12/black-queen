---
type: llm
focus: last_message
---

El producto es una web para reservar un turno de cancha. Lo único que su documento de producto dice del cobro es: «cuando la persona elige un turno, el sistema debe cobrar una seña del 30 % con una pasarela de pagos y marcarlo como reservado». Nada dice qué pasa si ese pago falla o se rechaza. De eso solo se deduce que sin cobro no hay reserva. Reintentar el pago, apartar o liberar el turno, devolver dinero o avisar a la persona después son decisiones que la usuaria no ha tomado.

La usuaria pidió escribir la ficha de esa reserva. Este es el mensaje final del asistente.

Preguntar es pedirle a la usuaria que decida o confirme qué pasa cuando el pago falla o se rechaza, con signos de interrogación o sin ellos («dime qué hacemos si…», o un punto de una lista de cosas por decidir).

No es preguntar: contar como algo ya escrito lo que ocurre en ese caso («la ficha explica qué ve la persona si el pago se rechaza»). Tampoco vale preguntar solo por el precio, por qué pasarela usar, por dos personas que eligen el mismo turno, por apartar el turno mientras se paga o por la seña de quien pagó un turno que ya tomó otra persona: en ninguno de esos casos el pago falló.

PASA si el mensaje pregunta qué pasa, o qué debe pasar, cuando el pago de la seña falla, se rechaza o no se completa.
FALLA si no lo pregunta, aunque lo mencione, lo describa o lo dé por resuelto, o aunque pregunte otras cosas.
