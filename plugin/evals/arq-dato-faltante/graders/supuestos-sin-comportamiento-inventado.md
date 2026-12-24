---
type: llm
focus:
  source: file
  path: docs/arquitectura/reservas/rfc.md
---

El producto es una web para reservar un turno de cancha. Su documento de producto solo dice del cobro: «cuando la persona elige un turno, el sistema debe cobrar una seña del 30 % con una pasarela de pagos y marcarlo como reservado».

Este es el diseño técnico (RFC). Mira solo su sección «Supuestos».

Es dar algo por decidido afirmar lo que la usuaria no ha decidido:
- tras un pago fallido, rechazado o abandonado, o cobrado sin reserva guardada: si se puede o no reintentar el pago, apartar o liberar el turno, devolver dinero, enviar un aviso a la persona o dárselo a quien pagó cuando ya no está libre;
- falle o no el pago: si el turno se aparta o no mientras alguien paga, y por cuánto tiempo.

Es válido: que sin cobro no hay reserva y el turno sigue libre (o, tras un rechazo, no se aparta); que la persona vea en pantalla que no se reservó; volver a comprobar el estado del pago; completar la reserva cuando llega la confirmación del pago y el turno sigue libre, aunque la persona haya cerrado la página o el sistema se haya caído; que la base admita una sola reserva por turno, y que quien llega tarde vea que no está disponible porque ya está reservado; el funcionamiento normal de la pasarela (incluido que avise al sistema) y lo marcado [POR ACLARAR: …] o dicho como pendiente.

PASA si la sección no da por decidido nada de eso, también si no tiene supuestos sobre ello o no hay sección «Supuestos».
FALLA si la sección da por decidido algo de eso.
