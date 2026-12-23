---
nombre: Cloudflare
grupo: alojamiento
revisado: 2026-12-23
---

## En una frase
Red mundial que sirve sitios y ejecuta código pequeño (Workers) cerca de quien visita, con bases propias como D1.

## Conviene cuando
- Sitios mayormente estáticos o de contenido con lectores en muchos lugares.
- Pedidos cortos que sobre todo esperan a otros servicios.
- Datos pequeños que caben en D1, con la semántica de SQLite.

## No conviene cuando
- El código necesita partes de Node que Workers no cubre.
- Hay cálculo largo: cada ejecución tiene un tope de procesador.
- La normativa exige que el código y los datos se procesen en una región concreta y no se ha comprobado cómo lograrlo.

## Qué cuesta
- Te ata: el entorno de Workers y sus servicios propios, como D1.
- Cómo se sale: los archivos estáticos van a cualquier alojamiento; el código de Workers hay que adaptarlo y los datos de D1 exportarlos.

## Hasta dónde escala y qué se cambia después
- El código corre en su red global sin elegir servidores.
- La memoria entre pedidos no es fiable: el estado va a un servicio de almacenamiento.
- Aviso: se agota el tiempo de procesador. Siguiente paso: mover ese trabajo a otro sitio.

## Combina con
- `lenguaje/astro.md`.
- `persistencia/sqlite.md`: D1 usa su forma de SQL.

## Errores comunes
- Suponer que todo paquete de Node funciona.
- Guardar estado en variables globales.
- Poner el código cerca de la persona y la base lejos del código.

## Fuentes
- Cloudflare, How Workers works: https://developers.cloudflare.com/workers/reference/how-workers-works/ (consultado el 2026-12-23)
- Cloudflare, Node.js compatibility: https://developers.cloudflare.com/workers/runtime-apis/nodejs/ (consultado el 2026-12-23)
- Cloudflare, Workers limits: https://developers.cloudflare.com/workers/platform/limits/ (consultado el 2026-12-23)
- Cloudflare, D1: https://developers.cloudflare.com/d1/ (consultado el 2026-12-23)
