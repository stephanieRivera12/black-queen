---
nombre: Móvil con Flutter
grupo: lenguaje
revisado: 2026-12-23
---

## En una frase
Herramienta para crear aplicaciones de móvil, web y escritorio en Dart, que se compila a código de la máquina.

## Conviene cuando
- El equipo sabe Dart, o no está atado a JavaScript y puede aprenderlo.
- Se quiere que la interfaz se vea igual en todas las plataformas.
- Aplicación instalada con cámara o que funcione sin conexión.

## No conviene cuando
- Un sitio de texto para leer o que deba encontrarse en buscadores: su web no está pensada para eso.
- El equipo ya domina React y no hay nada que Flutter dé de más.

## Qué cuesta
- Aprender Dart.
- Trabajar sin conexión exige guardar en el teléfono y sincronizar.
- Lo propio de cada plataforma pasa por complementos o código nativo.

## Hasta dónde escala y qué se cambia después
- La misma base puede compilar a web para partes que son aplicación.
- Aviso: los datos del teléfono y del servidor no coinciden. Siguiente paso: una capa que junte ambas fuentes y marque lo pendiente.

## Combina con
- `persistencia/sqlite.md`: datos en el teléfono.
- `codigo/capas.md`: la interfaz separada de dónde salen los datos.

## Errores comunes
- Que cada pantalla decida por su cuenta si lee del teléfono o de la red.
- Publicar en web un sitio de contenido y esperar que los buscadores lo lean.

## Fuentes
- Flutter, Architectural overview: https://docs.flutter.dev/resources/architectural-overview (consultado el 2026-12-23)
- Flutter, Offline-first support: https://docs.flutter.dev/app-architecture/design-patterns/offline-first (consultado el 2026-12-23)
- Flutter, Take a picture using the camera: https://docs.flutter.dev/cookbook/plugins/picture-using-camera (consultado el 2026-12-23)
- Flutter, Web FAQ: https://docs.flutter.dev/platform-integration/web/faq (consultado el 2026-12-23)
