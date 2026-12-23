Ana, la ficha de F-001 está escrita, pero **sigue en borrador**. Cuenta el recorrido completo, los errores, los permisos y los diagramas. Los datos que no aparecen en ningún documento quedaron marcados `[POR ACLARAR]`. El validador de estructura pasa, pero el cobro no se puede construir hasta resolver esas marcas.

**Necesito que me respondas**

1. **Precio:** ¿cuánto cuesta un turno, en qué moneda y quién lo define? ¿Cambia según el día o la hora? De ahí sale la seña del 30 %.
2. **Horarios:** ¿qué días y horas se ofrecen, y con cuánta anticipación se puede reservar?
3. **Carga de turnos:** ¿quién los carga? Ninguna funcionalidad de la lista los crea.
4. **Devolución:** ¿la seña se devuelve en algún caso? La persona debe saberlo antes de pagar.
5. **País:** ¿dónde está la cancha? Lo necesito para proponerte opciones de pasarela de pagos, que decidiremos en el siguiente mensaje.

**Para estos dos casos te propongo una respuesta. ¿Te sirven?**

6. **Dos personas quieren el mismo turno:** se aparta 10 minutos para quien empieza a pagar, y la otra lo ve como no disponible. Si aun así alguien paga y se queda sin turno, se le devuelve toda la seña.
7. **Se cobró la seña, pero la reserva no quedó confirmada:** la persona ve "Recibimos tu pago y estamos confirmando tu turno". El sistema lo reintenta y, si no lo logra, devuelve la seña y avisa a la administración.

**Supuestos nuevos (dime si alguno no va)**

- Se reserva sin crear una cuenta.
- El nombre y el teléfono son obligatorios. El nombre admite hasta 80 caracteres.
- No se ofrecen turnos cuya hora ya pasó.
- El turno queda reservado cuando la pasarela confirma el pago, no cuando la persona vuelve a la web.
- El botón de pagar se desactiva mientras se abre el pago.
- El nombre y el teléfono se borran un año después de la fecha del turno. La reserva y la referencia del pago se conservan.

**Dos avisos**

- `inicio.html` solo dice "Pantalla principal", así que el recorrido sale del PRD y no de una pantalla dibujada.
- `DESIGN.md` describe otra marca, "Taller Los Olivos", y no la cancha.

También agregué el enlace a la ficha en `README.md` y `rfc.md`, y los supuestos en `rfc.md`, que sigue aprobado. No consulté la web ni lancé la revisión. Con tus respuestas completo las marcas y te muestro la ficha para que la apruebes.

La ficha está en `docs/arquitectura/reservas/funcionalidades/F-001-reservar-turno/ficha.md`.