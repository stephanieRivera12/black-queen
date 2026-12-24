---
nombre: PostgreSQL
grupo: persistencia
revisado: 2026-12-23
---

## En una frase
Base de datos relacional con transacciones, relaciones que la propia base hace cumplir y columnas de documentos.

## Conviene cuando
- Forma de datos: cosas que se relacionan entre sí (clientes, reservas, pagos), con algún campo libre en `jsonb`.
- Consistencia: varios cambios deben ocurrir todos o ninguno, y lo confirmado no se pierde.
- Todavía no se sabe qué preguntas se le harán a los datos.

## No conviene cuando
- La aplicación va entera en un dispositivo, o nadie puede operar un servidor y tampoco habrá uno administrado.
- Solo se guarda y se lee por una clave, con picos que un solo servidor no aguanta.

## Qué cuesta
- Un servidor que operar o un servicio administrado que contratar.
- Cada conexión es un proceso del servidor: muchas conexiones cortas pesan.

## Hasta dónde escala y qué se cambia después
- Aviso: se agotan las conexiones, típico con funciones. Siguiente paso: un reparto de conexiones delante.
- Aviso: una consulta de texto se vuelve lenta. Siguiente paso: índices y la búsqueda de texto incluida.
- Siempre: copias de seguridad; los cimientos del proyecto piden además probarlas restaurando.

## Combina con
- `lenguaje/django.md` y los demás frameworks de servidor.
- `persistencia/redis.md`: caché delante, solo si hay una medida.
- `persistencia/busqueda-y-vectores.md`: extensión de vectores en la misma base.

## Errores comunes
- Guardar todo en `jsonb` y perder las relaciones.
- No declarar las claves foráneas y confiar en el programa.
- Cambiar el esquema a mano en vez de con migraciones.

## Fuentes
- PostgreSQL, Transactions: https://www.postgresql.org/docs/current/tutorial-transactions.html (consultado el 2026-12-23)
- PostgreSQL, Constraints: https://www.postgresql.org/docs/current/ddl-constraints.html (consultado el 2026-12-23)
- PostgreSQL, JSON Types: https://www.postgresql.org/docs/current/datatype-json.html (consultado el 2026-12-23)
- PostgreSQL, How Connections Are Established: https://www.postgresql.org/docs/current/connect-estab.html (consultado el 2026-12-23)
- PostgreSQL, Backup and Restore: https://www.postgresql.org/docs/current/backup.html (consultado el 2026-12-23)
