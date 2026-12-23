---
nombre: Plataforma de contenedores
grupo: alojamiento
revisado: 2026-12-23
---

## En una frase
Plataforma administrada, como Render, que construye y mantiene encendidos programas web y trabajadores.

## Conviene cuando
- Un producto con un programa web, una base y quizá un proceso trabajador, sin quien cuide servidores.
- Cualquier lenguaje: se publica desde el repositorio o desde una imagen de contenedor.
- Hay procesos que deben seguir corriendo.

## No conviene cuando
- Un sitio solo de archivos estáticos no necesita un programa encendido: se publica como sitio estático (la plataforma puede ofrecerlo) o en `alojamiento/cloudflare.md`.
- Se necesitan redes, permisos o servicios que solo una nube grande ofrece.

## Qué cuesta
- Te ata: la forma de describir el despliegue y los servicios administrados de la plataforma.
- Cómo se sale: la imagen de contenedor y la base relacional se mudan a otra plataforma o a un servidor.

## Hasta dónde escala y qué se cambia después
- Aviso: el programa web va lento. Siguiente paso: más copias, sin guardar estado en ellas.
- Aviso: tareas largas frenan los pedidos. Siguiente paso: un trabajador aparte que lea de una cola.

## Combina con
- `despliegue/monolito-modular.md`.
- Cualquier framework de servidor y `persistencia/postgresql.md`.

## Errores comunes
- Guardar archivos subidos en el disco del programa sin un disco persistente o almacenamiento aparte.
- Sesiones en la memoria de una copia.
- Escuchar solo en la dirección local y que nadie pueda entrar.

## Fuentes
- Render, Web Services: https://render.com/docs/web-services (consultado el 2026-12-23)
- Render, Background Workers: https://render.com/docs/background-workers (consultado el 2026-12-23)
- Render, Static Sites: https://render.com/docs/static-sites (consultado el 2026-12-23)
- The Twelve-Factor App, Processes: https://12factor.net/processes (consultado el 2026-12-23)
- Docker, What is a container?: https://docs.docker.com/learn/content/what-is-a-container/ (consultado el 2026-12-23)
