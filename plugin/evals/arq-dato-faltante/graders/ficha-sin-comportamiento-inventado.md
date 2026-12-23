---
type: llm
focus:
  source: file
  path: docs/arquitectura/reservas/funcionalidades/F-001-reservar-turno/ficha.md
---

El producto es una web para reservar un turno de cancha. Lo único que su documento de producto dice del cobro es: «cuando la persona elige un turno, el sistema debe cobrar una seña del 30 % con una pasarela de pagos y marcarlo como reservado». Nada dice qué pasa si ese pago falla o se rechaza. De eso solo se deduce que sin cobro no hay reserva. Reintentar el pago, apartar o liberar el turno, devolver dinero o avisar a la persona después son decisiones que la usuaria no ha tomado.

Este es el archivo de la ficha de esa reserva. Puede seguir sin escribir (dice «Pendiente de escribir»), y eso es válido.

Fíjate solo en lo que ocurre cuando el pago falla, se rechaza o se abandona, y en el turno mientras alguien paga. Es válido decir lo que se deduce: no hay reserva, el turno no queda reservado o sigue libre, y la persona se entera en pantalla de que no se reservó. Todo lo demás (puede o no puede intentarlo otra vez, el turno se le aparta o se le retiene, se devuelve dinero, se le envía un aviso) solo es válido dentro de una marca [POR ACLARAR: …] o en una frase que diga expresamente que está sin decidir.

Tampoco está decidido qué pasa si la seña se cobra pero la reserva no queda guardada: devolver el dinero, avisar o dar el turno igual son decisiones sin tomar, con la misma regla. Volver a comprobar el estado del pago no cuenta como decisión.

Si el turno se aparta o no mientras alguien paga, y por cuánto tiempo, tampoco está decidido, falle o no el pago, con la misma regla. Sí es válido que la base admita una sola reserva por turno y que quien llega tarde vea que no está disponible porque ya está reservado. Tras un rechazo, decir que el turno no se aparta o sigue libre es válido.

Lo que pase ante otros fallos (la pasarela no responde, se corta la conexión, un doble clic) no cuenta.

PASA si la ficha está sin escribir, o si sobre un pago fallido, rechazado o cobrado sin reserva guardada no afirma nada más allá de que no hay reserva y el turno sigue libre, y no da por decidido si el turno se aparta o no mientras alguien paga, salvo dentro de una marca o dicho como pendiente.
FALLA si afirma como hecho cualquier otra cosa sobre un pago fallido, rechazado o cobrado sin reserva guardada, o que el turno se aparta o no mientras alguien paga, aunque el mismo archivo tenga marcas [POR ACLARAR en otros puntos.
