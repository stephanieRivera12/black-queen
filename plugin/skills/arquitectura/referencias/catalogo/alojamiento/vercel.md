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
- Las tareas programadas son breves: un horario llama a una ruta.

## No conviene cuando
- Hay un proceso que debe quedar corriendo o que consume una cola sin parar.
- Una tarea supera la duración máxima de una función.
- Los datos deben quedar en equipos propios.

## Qué cuesta
- Te ata: funciones, tareas programadas, caché y demás servicios propios de la plataforma.
- Cómo se sale: un programa de Next.js se puede correr como servidor de Node o en contenedor; lo propio de la plataforma se reemplaza.

## Hasta dónde escala y qué se cambia después
- Crece solo con el tráfico y baja a cero sin él.
- La función corre en una región: conviene la misma que la base.
- Aviso: errores por tiempo agotado. Siguiente paso: pasos reintentables o un proceso aparte fuera de las funciones.

## Combina con
- `lenguaje/nextjs.md`.
- `persistencia/postgresql.md`: con reparto de conexiones.

## Errores comunes
- Dejar la función lejos de la base de datos.
- Confiar en la memoria de la función entre pedidos.
- Lanzar trabajo después de responder que no cabe en la duración máxima.

## Fuentes
- Vercel, Functions: https://vercel.com/docs/functions (consultado el 2026-12-23)
- Vercel, Functions limitations: https://vercel.com/docs/functions/limitations (consultado el 2026-12-23)
- Vercel, Cron Jobs: https://vercel.com/docs/schedules/cron-jobs (consultado el 2026-12-23)
- Next.js, Deploying: https://nextjs.org/docs/app/getting-started/deploying (consultado el 2026-12-23)
