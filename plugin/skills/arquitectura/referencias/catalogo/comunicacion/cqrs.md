---
nombre: CQRS (separar lectura y escritura)
grupo: comunicacion
revisado: 2026-12-22
---

## En una frase
Los cambios y las consultas pasan por modelos separados; es para casos minoritarios, porque en la mayoría de sistemas suma complejidad y riesgo.

## Conviene cuando
- En una parte concreta, las reglas al escribir son complejas y consultar pide los datos armados de otra forma.
- Las lecturas y las escrituras son muy desiguales, se ha medido que un solo modelo ya no aguanta y cada lado debe crecer por separado.

## No conviene cuando
- Un registro de clientes, citas o inventario que solo crea, lista y edita.
- Las reglas del negocio son simples.
- Se lee mucho más de lo que se escribe, pero nada medido lo está frenando.
- Solo unos pocos reportes pesados estorban: basta una base de reportes aparte.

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
