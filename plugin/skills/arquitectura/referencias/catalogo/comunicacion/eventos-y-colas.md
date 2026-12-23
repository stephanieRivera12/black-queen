---
nombre: Eventos y colas
grupo: comunicacion
revisado: 2026-12-22
---

## En una frase
Quien pide deja un mensaje y sigue; otro proceso lo atiende después, o varios se enteran de que algo pasó.

## Conviene cuando
- La persona no puede quedarse esperando a que termine: miles de correos, un reporte grande.
- Un trabajo ya no cabe en su ventana de tiempo.
- Un paso puede fallar y hay que reintentarlo sin repetir lo demás, aunque el volumen sea bajo: avisar a un proveedor después de cobrar.
- Llegan picos que superan lo que aguanta la parte lenta.

## No conviene cuando
- La persona espera la respuesta en el momento.
- El volumen es bajo y estable y ninguna señal de arriba aparece: la cola agrega piezas sin beneficio.
- Un proceso nocturno cabe en su horario y, si falla, se relanza entero: basta una tarea programada.
- Varias partes del mismo programa reaccionan a algo y ninguna señal de arriba aparece: basta llamarlas.
- Los pasos deben ocurrir en un orden estricto y no hay cómo garantizarlo.

## Qué cuesta
- Un sistema de colas que vigilar y un proceso que consume.
- El resultado no vuelve solo: hay que guardar el estado y avisar.
- Un mensaje puede llegar repetido: procesarlo dos veces no debe cobrar ni crear dos veces.

## Hasta dónde escala y qué se cambia después
- Se agregan consumidores que se reparten los mensajes.
- Aviso: la cola crece sin parar. Siguiente paso: más consumidores, sin ahogar la base de datos, o frenar la entrada.
- Aviso: importa el orden. Siguiente paso: usar sesiones u otro orden que ofrezca la cola.

## Combina con
- `comunicacion/directa.md`: responder "recibido" y procesar después.
- `despliegue/monolito-modular.md`: un proceso trabajador aparte con el mismo código.
- `despliegue/serverless.md`: la cola dispara funciones.

## Errores comunes
- No tener dónde apartar el mensaje que siempre falla.
- Usar un evento cuando en realidad se está dando una orden.
- Encadenar eventos hasta que nadie sabe cuál es el flujo completo.

## Fuentes
- Martin Fowler, What do you mean by "Event-Driven"?: https://martinfowler.com/articles/201701-event-driven.html (consultado el 2026-12-22)
- Azure Architecture Center, Queue-Based Load Leveling: https://learn.microsoft.com/en-us/azure/architecture/patterns/queue-based-load-leveling (consultado el 2026-12-22)
- Azure Architecture Center, Competing Consumers: https://learn.microsoft.com/en-us/azure/architecture/patterns/competing-consumers (consultado el 2026-12-22)
- Microsoft Learn, Common web application architectures (web, cola y trabajador): https://learn.microsoft.com/en-us/dotnet/architecture/modern-web-apps-azure/common-web-application-architectures (consultado el 2026-12-22)
