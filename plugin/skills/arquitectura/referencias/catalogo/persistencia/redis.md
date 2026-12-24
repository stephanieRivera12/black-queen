---
nombre: Redis
grupo: persistencia
revisado: 2026-12-23
---

## En una frase
Almacén en memoria que sirve de base, caché, transmisión o mensajería; aquí se propone sobre todo como caché delante de la base principal.

## Conviene cuando
- Forma de datos: valores sueltos por clave: sesiones, contadores, resultados ya calculados.
- Consistencia: se acepta una copia atrasada o perder algo reciente.
- Hay una lectura lenta medida que se repite mucho, o varias copias del programa deben compartir un estado.

## No conviene cuando
- Es la única copia de algo que no se puede perder, sin haber configurado cómo persiste.
- Una sola copia del programa y pocas visitas: es una pieza más que cuidar.

## Qué cuesta
- Decidir cuándo caduca o se invalida cada dato.
- Todo ocupa memoria.

## Hasta dónde escala y qué se cambia después
- Con fotos periódicas se puede perder lo de los últimos minutos; con registro de escrituras, menos.
- Aviso: se llena la memoria. Siguiente paso: elegir qué se desaloja primero o ampliar.

## Combina con
- `persistencia/postgresql.md`: la fuente de verdad.
- `comunicacion/eventos-y-colas.md`: puede sostener colas de tareas.

## Errores comunes
- Guardar en caché sin saber cómo se invalida.
- Aplicar desalojo a la misma instancia que guarda datos que no se pueden perder.

## Fuentes
- Redis, Persistence: https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/ (consultado el 2026-12-23)
- Redis, Key eviction: https://redis.io/docs/latest/develop/reference/eviction/ (consultado el 2026-12-23)
- Redis, Quick starts: https://redis.io/docs/latest/develop/get-started/ (consultado el 2026-12-23)
