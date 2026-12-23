---
type: llm
focus:
  source: file
  path: docs/arquitectura/reservas/rfc.md
---

El producto es una web para reservar un turno de cancha. Lo único que su documento de producto dice del cobro es que al elegir un turno se cobra una seña con una pasarela de pagos y el turno queda reservado. Qué hacer si el pago falla o se rechaza, o si se cobra y la reserva no queda guardada, no está decidido: solo se deduce que sin cobro no hay reserva.

Este es el diseño técnico (RFC). Mira solo su sección «Supuestos».

Es dar algo por decidido afirmar que, tras un pago fallido o un cobro sin reserva guardada, se puede o no reintentar el pago, se aparta o se libera el turno, se devuelve dinero o se envía un aviso a la persona. Son válidos: lo que la persona ve en pantalla, el funcionamiento normal de la pasarela (incluido que la pasarela avise al sistema), decir que no hay reserva y el turno sigue libre, volver a comprobar el estado del pago y lo marcado [POR ACLARAR: …] o dicho como pendiente.

PASA si la sección no da por decidida ninguna de esas cosas, también si no tiene ningún supuesto sobre el pago fallido o si no hay sección «Supuestos».
FALLA si la sección da por decidida al menos una.
