---
nombre: C# con ASP.NET Core
grupo: lenguaje
revisado: 2026-12-23
---

## En una frase
Framework web multiplataforma de .NET, con servidor, inyección de dependencias y seguridad incluidos.

## Conviene cuando
- El equipo sabe C# o la organización ya trabaja con .NET.
- Se quiere una API o una web con tipos fuertes y piezas ya integradas.
- Cambios en vivo, con SignalR, o tareas en segundo plano dentro del mismo programa.

## No conviene cuando
- Nadie conoce C# y el producto no pide nada propio de .NET.
- Solo hay contenido para leer.

## Qué cuesta
- Aprender su modelo de configuración, dependencias y ciclo de vida de los servicios.
- Elegir entre varias formas de hacer lo mismo: MVC, API mínima o Blazor.

## Hasta dónde escala y qué se cambia después
- Una tarea en segundo plano puede vivir en la web o pasar a un servicio trabajador aparte.
- Aviso: las tareas compiten con los pedidos. Siguiente paso: separarlas en ese servicio.

## Combina con
- `codigo/mvc.md`: su forma para webs de pantallas.
- `persistencia/postgresql.md`.
- `alojamiento/contenedores.md`.

## Errores comunes
- Usar desde una tarea de fondo un servicio de vida corta sin crear su ámbito.
- No atender la señal de apagado y cortar trabajo a medias.

## Fuentes
- Microsoft Learn, Overview of ASP.NET Core: https://learn.microsoft.com/en-us/aspnet/core/overview (consultado el 2026-12-23)
- Microsoft Learn, Background tasks with hosted services: https://learn.microsoft.com/en-us/aspnet/core/fundamentals/host/hosted-services (consultado el 2026-12-23)
