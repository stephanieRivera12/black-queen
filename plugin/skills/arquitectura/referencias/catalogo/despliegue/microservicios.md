---
nombre: Microservicios
grupo: despliegue
revisado: 2026-12-22
---

## En una frase
Varios servicios pequeños, cada uno con su área del negocio y sus datos, que se publican por separado y se hablan por la red.

## Conviene cuando
- El sistema ya es demasiado grande o complejo para manejarlo como un solo programa.
- Varios equipos necesitan publicar su parte sin esperar a los demás.
- Áreas del negocio con fronteras estables necesitan crecer por separado.

## No conviene cuando
- Un producto nuevo que aún no sabe si le sirve a alguien.
- El equipo nunca ha operado un sistema así, o es una sola persona.
- No hay publicación automática ni monitoreo.
- Las fronteras todavía cambian: mover funciones entre servicios es mucho más difícil que dentro de un programa.

## Qué cuesta
- Publicación, monitoreo y pruebas de cada servicio.
- La red agrega demora y fallos: cada llamada puede no responder.
- Los datos repartidos tardan en coincidir (consistencia eventual).

## Hasta dónde escala y qué se cambia después
- Cada servicio crece y se publica solo.
- Aviso: casi todo cambio toca varios servicios. Siguiente paso: redibujar las fronteras o juntarlos.

## Combina con
- `comunicacion/eventos-y-colas.md`: para que un servicio no dependa de que otro responda.
- `codigo/hexagonal.md` o `codigo/capas.md` dentro de cada servicio.
- `comunicacion/cqrs.md`: solo en el servicio que lo necesite.

## Errores comunes
- Empezar por aquí: casi todos los casos conocidos de éxito partieron de un monolito.
- Cadenas de llamadas que esperan unas a otras para responder a la persona.
- Compartir una base de datos entre servicios.
- No decidir qué ve la persona cuando un servicio falla.

## Fuentes
- James Lewis y Martin Fowler, Microservices: https://martinfowler.com/articles/microservices.html (consultado el 2026-12-22)
- Martin Fowler, Microservice Premium: https://martinfowler.com/bliki/MicroservicePremium.html (consultado el 2026-12-22)
- Martin Fowler, Monolith First: https://martinfowler.com/bliki/MonolithFirst.html (consultado el 2026-12-22)
- Microsoft Learn, Communication in a microservice architecture: https://learn.microsoft.com/en-us/dotnet/architecture/microservices/architect-microservice-container-applications/communication-in-microservice-architecture (consultado el 2026-12-22)
