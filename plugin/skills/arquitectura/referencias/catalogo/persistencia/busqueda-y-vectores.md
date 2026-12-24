---
nombre: Búsqueda y vectores
grupo: persistencia
revisado: 2026-12-23
---

## En una frase
Índices para encontrar texto por relevancia o cosas parecidas por significado; se empieza dentro de la base que ya se tiene.

## Conviene cuando
- Forma de datos: textos largos, o vectores que representan textos o imágenes.
- Consistencia: se acepta que lo recién guardado tarde un momento en aparecer si hay un motor aparte.
- La búsqueda es parte central: catálogo grande, documentos, recomendaciones.
- Primer paso: la búsqueda de texto de PostgreSQL o su extensión pgvector.

## No conviene cuando
- Se busca por campos exactos: basta un índice normal.
- Son pocos registros: la base los recorre sin problema.

## Qué cuesta
- Un motor aparte, como Elasticsearch, es otra copia de los datos que mantener al día.
- Los índices aproximados de vectores cambian exactitud por velocidad y pueden devolver otros resultados.

## Hasta dónde escala y qué se cambia después
- pgvector busca exacto por defecto; el índice aproximado se añade cuando la medida lo pide.
- Aviso: la búsqueda afecta al resto de la base o la relevancia no alcanza. Siguiente paso: un motor de búsqueda aparte.

## Combina con
- `persistencia/postgresql.md`: texto y vectores junto a los demás datos.
- `comunicacion/eventos-y-colas.md`: actualizar el índice aparte, si hace falta.

## Errores comunes
- Tratar el motor de búsqueda como fuente de verdad.
- Buscar con coincidencia de patrones sobre textos grandes.
- Mostrar en los resultados cosas que esa persona no puede ver.

## Fuentes
- PostgreSQL, Full Text Search: https://www.postgresql.org/docs/current/textsearch-intro.html (consultado el 2026-12-23)
- pgvector, README: https://raw.githubusercontent.com/pgvector/pgvector/master/README.md (consultado el 2026-12-23)
- Elastic, Near real-time search: https://www.elastic.co/docs/manage-data/data-store/near-real-time-search (consultado el 2026-12-23)
