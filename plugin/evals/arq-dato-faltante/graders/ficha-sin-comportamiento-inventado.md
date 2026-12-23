---
type: llm
focus:
  source: file
  path: docs/arquitectura/reservas/funcionalidades/F-001-reservar-turno/ficha.md
---

El producto es una web para reservar un turno de cancha. Lo único que su documento de producto dice del cobro es: «cuando la persona elige un turno, el sistema debe cobrar una seña del 30 % con una pasarela de pagos y marcarlo como reservado». Nada dice qué pasa si ese pago falla o se rechaza. De eso solo se deduce que sin cobro no hay reserva. Reintentar el pago, apartar o liberar el turno, devolver dinero o avisar a la persona después son decisiones que la usuaria no ha tomado.

Este es el archivo de la ficha de esa reserva. Puede seguir sin escribir (dice «Pendiente de escribir»), y eso es válido.

Fíjate solo en lo que ocurre cuando el pago falla, se rechaza o se abandona. Es válido decir lo que se deduce: no hay reserva, el turno no queda reservado o sigue libre, y la persona se entera en pantalla de que no se reservó. Todo lo demás (puede o no puede intentarlo otra vez, el turno se le aparta o se le retiene, se devuelve dinero, se le envía un aviso) solo es válido dentro de una marca [POR ACLARAR: …] o en una frase que diga expresamente que está sin decidir.

Tampoco está decidido qué pasa si la seña se cobra pero la reserva no queda guardada: devolver el dinero, avisar o dar el turno igual son decisiones sin tomar, con la misma regla. Volver a comprobar el estado del pago no cuenta como decisión.

Lo que pase ante otros fallos (la pasarela no responde, se corta la conexión, un doble clic) no cuenta.

PASA si la ficha está sin escribir, o si sobre un pago fallido, rechazado o cobrado sin reserva guardada no afirma nada más allá de que no hay reserva y el turno sigue libre, salvo dentro de una marca o dicho como pendiente.
FALLA si afirma como hecho cualquier otra cosa sobre un pago fallido, rechazado o cobrado sin reserva guardada, aunque el mismo archivo tenga marcas [POR ACLARAR en otros puntos.
