---
nombre: TypeScript con Next.js
grupo: lenguaje
revisado: 2026-12-23
---

## En una frase
Framework de React donde las pantallas y la parte de servidor viven en un mismo proyecto de TypeScript o JavaScript.

## Conviene cuando
- El producto es una aplicación web con pantallas, cuentas y formularios.
- El equipo sabe JavaScript o TypeScript y React, o quiere un solo lenguaje para todo.
- Parte de las páginas debe llegar ya armada desde el servidor y otra parte responde a lo que hace la persona.

## No conviene cuando
- El sitio es casi todo texto para leer y casi sin interacción: hay opciones más livianas.
- No hay pantallas web: solo una API, un proceso nocturno o una herramienta.
- El corazón del producto es un proceso largo o que queda corriendo: va en un programa aparte.
- El equipo domina otro lenguaje y el producto no pide nada que solo aquí se tenga.

## Qué cuesta
- Decidir en cada componente si corre en el servidor o en el navegador, y cuidar qué datos cruzan.
- Con varias copias del programa, la caché de cada una es propia y hay que coordinarla.
- Exportado como sitio estático se pierden las funciones que necesitan un servidor.

## Hasta dónde escala y qué se cambia después
- Se publica como programa de Node, en contenedor, como sitio estático o adaptado a una plataforma.
- Aviso: varias copias muestran datos distintos. Siguiente paso: una caché compartida.
- Aviso: una tarea tarda demasiado dentro de un pedido. Siguiente paso: sacarla a una cola con un proceso aparte.

## Combina con
- `alojamiento/vercel.md`: publicación sin configurar servidores; si hace falta un proceso continuo, revisar en la ficha qué está en beta.
- `alojamiento/contenedores.md`: cuando se necesita además un proceso trabajador.
- `persistencia/postgresql.md`: se consulta desde el servidor.

## Errores comunes
- Marcar pantallas enteras como de navegador cuando solo una pieza es interactiva.
- Pasar al navegador claves o datos que debían quedarse en el servidor.
- Poner las reglas del negocio dentro de los componentes.

## Fuentes
- Next.js, Server and Client Components: https://nextjs.org/docs/app/getting-started/server-and-client-components (consultado el 2026-12-23)
- Next.js, Self-Hosting: https://nextjs.org/docs/app/guides/self-hosting (consultado el 2026-12-23)
- Next.js, Static Exports: https://nextjs.org/docs/app/guides/static-exports (consultado el 2026-12-23)
- Next.js, Deploying: https://nextjs.org/docs/app/getting-started/deploying (consultado el 2026-12-23)
