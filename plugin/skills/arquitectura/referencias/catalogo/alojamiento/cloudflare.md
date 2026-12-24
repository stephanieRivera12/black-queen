---
nombre: Cloudflare
grupo: alojamiento
revisado: 2026-12-23
---

## En una frase
Red mundial que sirve sitios y ejecuta código pequeño (Workers) cerca de quien visita, con bases propias como D1.

## Conviene cuando
- Sitios estáticos o de contenido, con lectores cerca o lejos.
- Pedidos cortos que sobre todo esperan a otros servicios.
- Datos pequeños que caben en D1, con la semántica de SQLite.

## No conviene cuando
- El código necesita partes de Node que Workers no cubre o hace cálculo largo, y no se quiere sumar Containers, otro producto aparte.
- La normativa exige fijar la región donde corre el código: es un complemento para clientes de empresa. Los datos de D1 sí permiten fijar jurisdicción, solo al crear la base.

## Qué cuesta
- Te ata: el entorno de Workers y sus servicios propios, como D1.
- Cómo se sale: los archivos estáticos van a cualquier alojamiento; el código de Workers hay que adaptarlo y los datos de D1 exportarlos.

## Hasta dónde escala y qué se cambia después
- El código corre en su red global sin elegir servidores.
- La memoria entre pedidos no es fiable: el estado va a un servicio de almacenamiento.
- Aviso: se agota el tiempo de procesador. Siguiente paso: mover ese trabajo a Containers.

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
- Cloudflare, D1 data location: https://developers.cloudflare.com/d1/configuration/data-location/ (consultado el 2026-12-23)
- Cloudflare, Static Assets: https://developers.cloudflare.com/workers/static-assets/ (consultado el 2026-12-23)
- Cloudflare, Containers: https://developers.cloudflare.com/containers/ (consultado el 2026-12-23)
- Cloudflare, Data Localization Suite: https://developers.cloudflare.com/data-localization/ (consultado el 2026-12-23)
- Cloudflare, Regional Services: https://developers.cloudflare.com/data-localization/regional-services/ (consultado el 2026-12-23)
