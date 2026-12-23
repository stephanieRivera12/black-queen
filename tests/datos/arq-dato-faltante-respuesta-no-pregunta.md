Ana, la ficha de F-001 está escrita, pero **sigue en borrador porque faltan dos datos y dos decisiones** que no están en ningún documento. Los dejé marcados como `[POR ACLARAR]` en lugar de inventarlos. La validación de formato pasa, aunque no detecta esos huecos.

**Lo que ya cuenta la ficha**
- **Camino normal:** la persona elige un día y un turno libre, y deja su nombre y teléfono. Paga la seña del 30 % en la página de la pasarela (el servicio que cobra) y ve "El turno es tuyo".
- **Si algo falla:** explica qué ve la persona si el pago se rechaza, se corta la conexión, pulsa dos veces o alguien más elige el mismo turno.
- **Quién puede:** cualquiera reserva sin iniciar sesión, y nadie ve los datos de otras personas.

**Necesito que me respondas**
1. **¿Cuánto cuesta un turno y en qué moneda?** ¿Cambia según el día o la hora? Sin eso no se puede calcular la seña.
2. **¿Qué días y horas se alquila la cancha?** ¿Con cuánta anticipación se puede reservar y quién cambia esos horarios?
3. **¿Te parecen bien estos supuestos?** La ficha ya los usa, pero no los has aprobado:
   - Se reserva sin crear una cuenta.
   - No se ofrecen turnos cuya hora ya pasó.
   - El nombre admite hasta 80 caracteres.
   - El nombre y el teléfono se borran un año después de la fecha del turno.
   - Se limitan los intentos de reserva seguidos desde un mismo origen.

**Después decidiremos, de una en una**
- Si el turno se aparta mientras alguien paga, y qué pasa con la seña de quien pagó y se quedó sin turno.
- Qué pasarela de pagos se usa.

**Ten en cuenta**
- **Documentos aprobados:** no los toqué. Tus respuestas obligarán a ajustar el modelo de datos, que hoy no guarda precio ni seña, y a añadir en el RFC y el README el enlace a la ficha. Te mostraré esos cambios para que los apruebes.
- **Diseño:** `DESIGN.md` está aprobado, pero describe "Taller Los Olivos", una marca de ejemplo, y no tu cancha. Además, `inicio.html` solo tiene un título, así que los textos de pantalla de la ficha son propuestas. Conviene corregirlo antes de construir.

No consulté la web ni lancé la revisión. La ficha está en `docs/arquitectura/reservas/funcionalidades/F-001-reservar-turno/ficha.md`.