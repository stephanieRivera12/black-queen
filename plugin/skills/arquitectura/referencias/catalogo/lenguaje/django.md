---
nombre: Python con Django
grupo: lenguaje
revisado: 2026-12-23
---

## En una frase
Framework completo de Python: modelos, migraciones, pantallas y un panel de administración ya hecho.

## Conviene cuando
- El equipo sabe Python.
- Una web con datos relacionados que alguien debe cargar y corregir: el panel ahorra construir esas pantallas.
- Contenido o gestión con formularios, servido como HTML.

## No conviene cuando
- El producto es solo una API pequeña: trae más de lo que se usa.
- La interfaz es muy interactiva: habrá que sumar un frontend aparte en otro lenguaje.
- Lo principal son miles de conexiones abiertas a la vez: la parte asíncrona existe, pero hay que montarla entera.

## Qué cuesta
- Seguir las convenciones del framework para modelos, URLs y configuración.
- Mezclar código síncrono y asíncrono tiene un coste de adaptación en cada cruce.

## Hasta dónde escala y qué se cambia después
- Aviso: una petición espera a un servicio lento. Siguiente paso: tarea aparte o vista asíncrona bajo ASGI.
- Aviso: las consultas de listados pesan. Siguiente paso: revisar índices y consultas antes de cambiar de framework.

## Combina con
- `codigo/mvc.md`: es su forma natural.
- `persistencia/postgresql.md`: datos relacionados con migraciones.
- `alojamiento/contenedores.md`: un programa web y, si hace falta, un proceso trabajador.

## Errores comunes
- Usar el panel de administración como pantalla del cliente final.
- Meter las reglas en las vistas.
- Poner vistas asíncronas con piezas intermedias síncronas y no ganar nada.

## Fuentes
- Django, Django at a glance: https://docs.djangoproject.com/en/stable/intro/overview/ (consultado el 2026-12-23)
- Django, Asynchronous support: https://docs.djangoproject.com/en/stable/topics/async/ (consultado el 2026-12-23)
