---
nombre: TypeScript con Angular
grupo: lenguaje
revisado: 2026-12-28
---

## En una frase
Framework completo para aplicaciones web grandes: trae rutas, formularios y una forma única de organizar las pantallas.

## Conviene cuando
- El equipo ya sabe Angular: es la señal principal.
- Una aplicación interna o de gestión con muchas pantallas y formularios, y una API aparte.
- Varias personas tocan las mismas pantallas y conviene que todo se escriba igual.

## No conviene cuando
- Pocas pantallas, o una sola persona que no lo conoce: hay mucho que aprender antes de empezar.
- El sitio es sobre todo contenido para leer.
- No hay pantallas web.

## Qué cuesta
- Aprender sus piezas: componentes, señales, plantillas, inyección de dependencias y formularios.
- Por defecto la página se arma en el navegador, y así aparece peor en buscadores.
- Armarla en el servidor lo mejora, pero necesita dónde correr: un programa de Node u otra plataforma compatible.

## Hasta dónde escala y qué se cambia después
- Cada ruta elige si se arma en el navegador, en el servidor o antes de publicar.
- Aviso: unas páginas necesitan buscadores o cargar antes. Siguiente paso: armar solo esas en el servidor o de antemano.
- Aviso: varios equipos se estorban en las mismas pantallas. Siguiente paso: dividirlas por áreas dentro del mismo proyecto.

## Combina con
- `lenguaje/spring.md`, `lenguaje/dotnet.md` o `lenguaje/node-api.md` para la API.
- `alojamiento/cloudflare.md`: publicado como archivos.
- `alojamiento/contenedores.md`: si alguna página se arma en el servidor.

## Errores comunes
- Publicar los archivos sin enviar las rutas desconocidas a `index.html`: al recargar, la página no aparece.
- Confiar en que la pantalla esconda algo: los permisos se comprueban en la API.
- Elegirlo para tres pantallas porque "es el de las empresas".

## Fuentes
- Angular, What is Angular?: https://angular.dev/overview (consultado el 2026-12-28)
- Angular, Essentials: https://angular.dev/essentials (consultado el 2026-12-28)
- Angular, Server-side and hybrid rendering: https://angular.dev/guide/ssr (consultado el 2026-12-28)
- Angular, Deployment: https://angular.dev/tools/cli/deployment (consultado el 2026-12-28)
