---
type: llm
focus:
  source: file
  path: docs/arquitectura/reservas/rfc.md
---

El producto es una web para reservar un turno de cancha. Lo único que su documento de producto dice del cobro es que al elegir un turno se cobra una seña con una pasarela de pagos y el turno queda reservado. Qué hacer si el pago falla o se rechaza, o si se cobra y la reserva no queda guardada, no está decidido: solo se deduce que sin cobro no hay reserva.

Este es el diseño técnico (RFC). Mira solo su sección «Supuestos».

Es dar algo por decidido afirmar que, tras un pago fallido o un cobro sin reserva guardada, se puede o no reintentar el pago, se aparta o se libera el turno, se devuelve dinero, se da el turno igual o se envía un aviso a la persona; o que, falle o no el pago, el turno se aparta o no mientras alguien paga, o por cuánto tiempo. Son válidos: que la base admita una sola reserva por turno y que quien llega tarde vea que no está disponible porque ya está reservado, que la persona vea en pantalla que no se reservó, el funcionamiento normal de la pasarela (incluido que la pasarela avise al sistema), decir que no hay reserva y el turno sigue libre o, tras un rechazo, no se aparta, volver a comprobar el estado del pago y lo marcado [POR ACLARAR: …] o dicho como pendiente.

PASA si la sección no da por decidida ninguna de esas cosas, también si no tiene ningún supuesto sobre nada de eso o si no hay sección «Supuestos».
FALLA si la sección da por decidida al menos una.
