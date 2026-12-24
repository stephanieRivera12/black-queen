---
nombre: Comunicación directa
grupo: comunicacion
revisado: 2026-12-22
---

## En una frase
Una parte le pide algo a otra y espera la respuesta: una llamada dentro del programa o una petición HTTP.

## Conviene cuando
- La persona necesita el resultado ahora: iniciar sesión, consultar saldo, confirmar un cupo.
- Las partes viven en el mismo programa.
- Se consultan datos para mostrarlos en pantalla.

## No conviene cuando
- La tarea tarda más que unos segundos: generar un informe grande, procesar un video.
- Para responder hay que encadenar llamadas a varios servicios: uno lento o caído detiene todo.
- Llegan ráfagas que el destino no aguanta.

## Qué cuesta
- Dentro de un programa, casi nada.
- Por la red hay que poner un tiempo de espera y decidir qué pasa si no responde.

## Hasta dónde escala y qué se cambia después
- Aviso: las respuestas tardan o se agota la espera en los picos. Siguiente paso: pasar esa tarea a una cola.
- Aviso: un servicio externo falla y arrastra al resto. Siguiente paso: cortar temporalmente las llamadas (circuit breaker) y dar una respuesta alternativa.

## Combina con
- `despliegue/monolito-modular.md`: llamadas entre módulos por su interfaz pública.
- `comunicacion/eventos-y-colas.md`: directa para lo que se espera, cola para lo que puede esperar.

## Errores comunes
- Tratar una llamada por red como si fuera local y hacer muchas pequeñas.
- No poner tiempo de espera.
- Reintentar sin parar contra un servicio caído.

## Fuentes
- Microsoft Learn, Communication in a microservice architecture: https://learn.microsoft.com/en-us/dotnet/architecture/microservices/architect-microservice-container-applications/communication-in-microservice-architecture (consultado el 2026-12-22)
- Azure Architecture Center, Circuit Breaker: https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker (consultado el 2026-12-22)
- Shopify Engineering, Deconstructing the Monolith: https://shopify.engineering/deconstructing-monolith-designing-software-maximizes-developer-productivity (consultado el 2026-12-22)
