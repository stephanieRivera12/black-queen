---
nombre: CQRS (separar lectura y escritura)
grupo: comunicacion
revisado: 2026-12-22
---

## En una frase
Se usa un modelo para cambiar la información y otro distinto para consultarla.

## Conviene cuando
- En una parte concreta, escribir tiene reglas complejas y leer pide una forma muy distinta.
- Se lee muchísimo más de lo que se escribe y cada lado debe crecer por separado.
- Muchas personas cambian los mismos datos y las órdenes expresan intenciones ("reservar habitación").

## No conviene cuando
- Un registro de clientes, citas o inventario que solo crea, lista y edita.
- Las reglas del negocio son simples.
- Solo un par de reportes pesados estorban: basta una base de reportes aparte.

## Qué cuesta
- Dos modelos que mantener y un salto de mentalidad para el equipo.
- Con dos bases de datos, la lectura puede mostrar datos viejos por un momento.
- Con mensajes de por medio, hay que manejar fallos, repetidos y reintentos.

## Hasta dónde escala y qué se cambia después
- Se empieza con dos modelos sobre la misma base.
- Aviso: las lecturas saturan esa base. Siguiente paso: una base de lectura propia, sincronizada.

## Combina con
- `codigo/slices-verticales.md`: cada slice ya es de lectura o de escritura.
- `comunicacion/eventos-y-colas.md`: para actualizar la base de lectura.

## Errores comunes
- Aplicarlo a todo el sistema en vez de a la parte que lo pide.
- Confundirlo con guardar el historial de eventos (event sourcing): se puede usar sin él.
- No pensar qué pasa si la persona decide con un dato desactualizado.

## Fuentes
- Martin Fowler, CQRS: https://martinfowler.com/bliki/CQRS.html (consultado el 2026-12-22)
- Azure Architecture Center, CQRS pattern: https://learn.microsoft.com/en-us/azure/architecture/patterns/cqrs (consultado el 2026-12-22)
- Martin Fowler, What do you mean by "Event-Driven"?: https://martinfowler.com/articles/201701-event-driven.html (consultado el 2026-12-22)
