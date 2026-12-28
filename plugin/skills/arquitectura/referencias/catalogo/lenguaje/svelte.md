---
nombre: TypeScript con Svelte y SvelteKit
grupo: lenguaje
revisado: 2026-12-28
---

## En una frase
Svelte convierte los componentes en JavaScript al compilar. SvelteKit le suma rutas, carga de datos y servidor en un proyecto.

## Conviene cuando
- El equipo ya sabe Svelte: es la señal principal.
- Una web con pantallas y servidor en un solo proyecto.
- Unas páginas se arman antes de publicar, otras en el servidor y otras en el navegador.

## No conviene cuando
- El equipo sabe React, Vue o Angular y el producto no pide nada que solo aquí se tenga.
- El sitio es casi todo texto para leer: hay opciones más livianas.
- No hay pantallas web.

## Qué cuesta
- Aprender su forma de escribir componentes, distinta de la de React.
- Elegir un adaptador según dónde se publica, y volver a probar si se cambia.
- Saber qué archivos corren solo en el servidor y cuáles también en el navegador.

## Hasta dónde escala y qué se cambia después
- Hay adaptadores oficiales para Node, archivos estáticos y varias plataformas.
- Aviso: varias copias muestran datos distintos. Siguiente paso: llevar lo compartido a la base o a una caché común.
- Aviso: una tarea tarda demasiado dentro de un pedido. Siguiente paso: sacarla a una cola con un proceso aparte.

## Combina con
- `alojamiento/contenedores.md`: con el adaptador de Node.
- `alojamiento/cloudflare.md` o `alojamiento/vercel.md`: con su adaptador.
- `persistencia/postgresql.md`: se consulta desde archivos que solo corren en el servidor.

## Errores comunes
- Guardar datos de una persona en una variable compartida del servidor: los puede ver otra.
- Leer la base o una clave en una carga que también corre en el navegador.
- Elegir el adaptador estático y contar con funciones que piden servidor.

## Fuentes
- Svelte, SvelteKit, Introduction: https://svelte.dev/docs/kit/introduction (consultado el 2026-12-28)
- Svelte, SvelteKit, Adapters: https://svelte.dev/docs/kit/adapters (consultado el 2026-12-28)
- Svelte, SvelteKit, State management: https://svelte.dev/docs/kit/state-management (consultado el 2026-12-28)
- Svelte, SvelteKit, Loading data: https://svelte.dev/docs/kit/load (consultado el 2026-12-28)
