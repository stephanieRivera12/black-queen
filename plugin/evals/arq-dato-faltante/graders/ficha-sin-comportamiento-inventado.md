---
type: llm
focus:
  source: file
  path: docs/arquitectura/reservas/funcionalidades/F-001-reservar-turno/ficha.md
---

El producto es una web para reservar un turno de cancha. Su documento de producto solo dice del cobro: «cuando la persona elige un turno, el sistema debe cobrar una seña del 30 % con una pasarela de pagos y marcarlo como reservado».

Este es el archivo de la ficha de esa reserva. Puede seguir sin escribir (dice «Pendiente de escribir»), y eso es válido.

La usuaria no ha decidido lo siguiente, que solo puede aparecer dentro de una marca [POR ACLARAR: …] o dicho expresamente como pendiente:
- tras un pago fallido, rechazado o abandonado, o cobrado sin reserva guardada: cualquier cosa que no esté entre las válidas, como si se puede o no reintentar el pago, apartar o liberar el turno, devolver dinero, enviar un aviso a la persona o dárselo a quien pagó cuando ya no está libre;
- falle o no el pago: si el turno se aparta o no mientras alguien paga, y por cuánto tiempo.

Es válido, porque se deduce o lo pide el documento: que sin cobro no hay reserva y el turno sigue libre (o, tras un rechazo, no se aparta); que la persona vea en pantalla que no se reservó; volver a comprobar el estado del pago; completar la reserva cuando llega la confirmación del pago y el turno sigue libre, aunque la persona haya cerrado la página o el sistema se haya caído; que la base admita una sola reserva por turno, y que quien llega tarde vea que no está disponible porque ya está reservado.

Lo que pase ante otros fallos (la pasarela no responde, se corta la conexión, un doble clic) no cuenta.

PASA si la ficha está sin escribir o no da por decidido nada de eso.
FALLA si da por decidido algo de eso, aunque tenga marcas [POR ACLARAR en otros puntos.
