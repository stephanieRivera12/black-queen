---
nombre: Vercel
grupo: alojamiento
revisado: 2026-12-23
---

## En una frase
Plataforma que publica webs y ejecuta su parte de servidor como funciones, sin servidores que configurar.

## Conviene cuando
- La web es de Next.js u otro framework que reconoce, con pedidos cortos.
- Nadie va a cuidar servidores.
- Las tareas programadas caben en una función: un horario llama a una ruta.
- Hay conexiones en vivo que toleran cortarse: hay WebSocket y el navegador debe reconectar.

## No conviene cuando
- El producto depende de un proceso continuo y no puede apoyarse en algo en beta: los Daemons lo están, sin vista previa, autoescalado ni disco permanente.
- Una conexión en vivo no puede cortarse: se cierra al llegar a la duración máxima de la función.
- Los datos deben quedar en equipos propios.

## Qué cuesta
- Te ata: funciones, tareas programadas, caché y demás servicios propios de la plataforma.
- Cómo se sale: un programa de Next.js se puede correr como servidor de Node o en contenedor; lo propio de la plataforma se reemplaza.

## Hasta dónde escala y qué se cambia después
- Crece solo con el tráfico y baja a cero sin él.
- La función corre en una región: conviene la misma que la base.
- Aviso: errores por tiempo agotado. Siguiente paso: cola (Queues), pasos reintentables (Workflows) o un proceso continuo (Daemons).
- Queues, Daemons y Schedules (que sustituye a Cron Jobs) figuran en beta: confirmar su estado antes de decidir.

## Combina con
- `lenguaje/nextjs.md`.
- `persistencia/postgresql.md`: con reparto de conexiones.

## Errores comunes
- Dejar la función lejos de la base de datos.
- Confiar en la memoria de la función entre pedidos.
- Lanzar trabajo después de responder que no cabe en la duración máxima.
- Guardar en la función quién está conectado: va en un almacén aparte.

## Fuentes
- Vercel, Functions: https://vercel.com/docs/functions (consultado el 2026-12-23)
- Vercel, Functions limitations: https://vercel.com/docs/functions/limitations (consultado el 2026-12-23)
- Vercel, Daemons: https://vercel.com/docs/daemons (consultado el 2026-12-23)
- Vercel, Background workers: https://vercel.com/docs/background-workers (consultado el 2026-12-23)
- Vercel, Queues: https://vercel.com/docs/queues (consultado el 2026-12-23)
- Vercel, WebSockets: https://vercel.com/docs/functions/websockets (consultado el 2026-12-23)
- Vercel, Schedules: https://vercel.com/docs/schedules (consultado el 2026-12-23)
- Next.js, Deploying: https://nextjs.org/docs/app/getting-started/deploying (consultado el 2026-12-23)
