---
nombre: TypeScript con React y Vite
grupo: lenguaje
revisado: 2026-12-28
---

## En una frase
Aplicación de React que corre entera en el navegador: Vite la convierte en archivos y los datos los da una API aparte.

## Conviene cuando
- El producto se usa detrás de un inicio de sesión: paneles, bandejas o editores que no buscan salir en buscadores.
- Ya hay una API, o el servidor va en otro lenguaje que el equipo domina.
- El equipo sabe React.

## No conviene cuando
- Las páginas deben aparecer en buscadores o verse muy rápido la primera vez: llegan vacías y se arman en el navegador.
- Una sola persona hace pantallas y servidor en TypeScript: un proyecto junto lleva menos piezas.
- El equipo no sabe JavaScript.

## Qué cuesta
- Vite no trae rutas ni carga de datos: se eligen, se configuran y se mantienen aparte.
- Son dos programas, pantalla y API, que se publican y cambian por separado.
- Si cada componente pide lo suyo al aparecer, las peticiones salen una detrás de otra.

## Hasta dónde escala y qué se cambia después
- Lo que se publica son archivos: los sirve cualquier alojamiento estático.
- Aviso: hace falta salir en buscadores o acortar la primera carga. Siguiente paso: pasar esas páginas a un framework con servidor.
- Aviso: el código propio de rutas y datos ya parece un framework. Siguiente paso: usar uno hecho.

## Combina con
- `lenguaje/node-api.md`, `lenguaje/fastapi.md`, `lenguaje/spring.md`, `lenguaje/dotnet.md` o `lenguaje/go.md` para la API.
- `alojamiento/cloudflare.md`: para los archivos de la pantalla.

## Errores comunes
- Poner una clave en una variable `VITE_*`: queda en el código que recibe el navegador.
- Publicar con `vite preview`, que solo sirve para revisar en el computador.
- Confiar en que la pantalla esconda algo: los permisos se comprueban en la API.

## Fuentes
- React, Build a React app from Scratch: https://react.dev/learn/build-a-react-app-from-scratch (consultado el 2026-12-28)
- Vite, Getting Started: https://vite.dev/guide/ (consultado el 2026-12-28)
- Vite, Deploying a Static Site: https://vite.dev/guide/static-deploy.html (consultado el 2026-12-28)
- Vite, Env Variables and Modes: https://vite.dev/guide/env-and-mode.html (consultado el 2026-12-28)
