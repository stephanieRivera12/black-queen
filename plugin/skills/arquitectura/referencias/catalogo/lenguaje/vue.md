---
nombre: TypeScript con Vue y Nuxt
grupo: lenguaje
revisado: 2026-12-28
---

## En una frase
Vue arma pantallas por componentes. Nuxt le suma rutas, páginas ya armadas en el servidor y endpoints en el mismo proyecto.

## Conviene cuando
- El equipo ya sabe Vue: es la señal principal.
- Con Nuxt: una web con pantallas y servidor en un solo proyecto, o páginas que deben salir en buscadores.
- Solo con Vue: una aplicación detrás de un inicio de sesión con una API aparte, o pantallas añadidas a una web que ya existe.

## No conviene cuando
- El equipo sabe React o Angular y el producto no pide nada que solo aquí se tenga.
- El sitio es casi todo texto para leer: hay opciones más livianas.
- No hay pantallas web.

## Qué cuesta
- Con Nuxt, saber qué corre en el servidor, qué en el navegador y qué en los dos.
- Solo con Vue, la página se arma en el navegador: aparece peor en buscadores y tarda más en mostrar contenido.
- Mezclar páginas estáticas y al momento, ruta por ruta, no funciona si el sitio se genera entero como archivos.

## Hasta dónde escala y qué se cambia después
- Nuxt se publica como programa de Node, como archivos o adaptado a una plataforma.
- Aviso: una web solo de Vue necesita buscadores o cargar antes. Siguiente paso: pasarla a Nuxt.
- Aviso: una tarea tarda demasiado dentro de un pedido. Siguiente paso: sacarla a una cola con un proceso aparte.

## Combina con
- `alojamiento/contenedores.md`: Nuxt como programa encendido.
- `alojamiento/cloudflare.md`: el sitio publicado como archivos.
- `persistencia/postgresql.md`: se consulta desde el servidor, nunca desde la pantalla.

## Errores comunes
- Guardar datos de una persona en una variable compartida del servidor: los puede ver otra.
- Poner claves o permisos en la pantalla en lugar de en el servidor.
- Usar Nuxt solo por costumbre en un panel que ya tiene su API.

## Fuentes
- Vue, Ways of Using Vue: https://vuejs.org/guide/extras/ways-of-using-vue.html (consultado el 2026-12-28)
- Vue, State Management: https://vuejs.org/guide/scaling-up/state-management.html (consultado el 2026-12-28)
- Nuxt, Introduction: https://nuxt.com/docs/4.x/getting-started/introduction (consultado el 2026-12-28)
- Nuxt, Rendering Modes: https://nuxt.com/docs/4.x/guide/concepts/rendering (consultado el 2026-12-28)
- Nuxt, Deployment: https://nuxt.com/docs/4.x/getting-started/deployment (consultado el 2026-12-28)
