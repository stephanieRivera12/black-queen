---
nombre: API en Node
grupo: lenguaje
revisado: 2026-12-23
---

## En una frase
Un programa de Node que solo expone una API, en el mismo lenguaje que el navegador.

## Conviene cuando
- Otro programa o una aplicación móvil consume el producto, sin páginas que armar en el servidor.
- Hay muchas conexiones a la vez que pasan el tiempo esperando a la base o a la red.
- Cambios en vivo: un proceso que sigue encendido mantiene las conexiones abiertas.
- El equipo ya sabe JavaScript o TypeScript.

## No conviene cuando
- El trabajo principal es cálculo pesado: ocupa el hilo que atiende a todos.
- El producto es una web de pantallas: un framework completo ahorra montar dos proyectos.
- El equipo espera que el framework traiga cuentas, panel de administración y acceso a datos resueltos.

## Qué cuesta
- Elegir y unir aparte el framework web y el acceso a datos; algunos, como Fastify, ya traen validación por esquema.
- No bloquear el hilo principal es responsabilidad de quien programa.

## Hasta dónde escala y qué se cambia después
- Atiende muchas conexiones en un solo proceso mientras el trabajo sea de espera.
- Aviso: todo responde lento cuando alguien pide algo que calcula mucho. Siguiente paso: repartir el cálculo en trozos o mandarlo a hilos o procesos aparte.
- Aviso: un proceso no alcanza. Siguiente paso: varias copias sin estado en memoria.

## Combina con
- `lenguaje/react-native.md`: la aplicación móvil y su API comparten lenguaje.
- `codigo/capas.md`: el framework no impone una forma.
- `alojamiento/contenedores.md`: proceso siempre encendido.

## Errores comunes
- Usar funciones síncronas lentas dentro de un pedido.
- Aceptar entradas sin límite de tamaño que hagan trabajar de más al hilo principal.
- Guardar sesiones en la memoria del proceso.

## Fuentes
- Node.js, Introduction to Node.js: https://nodejs.org/learn/getting-started/introduction-to-nodejs (consultado el 2026-12-23)
- Node.js, Don't Block the Event Loop: https://nodejs.org/learn/asynchronous-work/dont-block-the-event-loop (consultado el 2026-12-23)
- Fastify, Validation and Serialization: https://fastify.dev/docs/latest/Reference/Validation-and-Serialization/ (consultado el 2026-12-23)
