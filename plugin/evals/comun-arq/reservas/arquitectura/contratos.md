# Contratos

- Las peticiones y respuestas van en JSON.
- Un error responde con un código y un mensaje en español.

## Llamadas

| Tema | Regla |
|---|---|
| Agrupar | Lo que una pantalla necesita junto llega en una sola respuesta. El servidor lo lee en una consulta, nunca una por fila |
| Caché | No se usa: las reservas cambian a cada momento. Las respuestas llevan `Cache-Control: no-store` |
| Reintentos | La web no repite sola: avisa y la persona decide |
| Máximos | 6 llamadas al abrir una pantalla y una semana de turnos por respuesta. La cantidad de llamadas no cambia con el número de filas |

## Listas

No aplica: la agenda muestra una semana de turnos, que no crece con el uso.
