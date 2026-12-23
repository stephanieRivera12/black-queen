---
nombre: TypeScript con Astro
grupo: lenguaje
revisado: 2026-12-23
---

## En una frase
Framework para sitios de contenido: arma las páginas en HTML y envía JavaScript solo donde hay interacción.

## Conviene cuando
- Revistas, blogs, documentación, sitios de marca o catálogos que se leen mucho más de lo que se usan.
- Importa aparecer en buscadores y que la página cargue rápido.
- Hay pocas piezas interactivas, sueltas dentro de la página.

## No conviene cuando
- El producto es una aplicación detrás de un inicio de sesión: paneles, bandejas, edición en vivo.
- Casi cada pantalla cambia según quién la mira.
- Nadie del equipo sabe JavaScript.

## Qué cuesta
- Separar qué es página estática y qué es isla interactiva.
- Para generar páginas en el momento del pedido hace falta un adaptador del alojamiento.

## Hasta dónde escala y qué se cambia después
- Las páginas generadas de antemano se sirven como archivos.
- Aviso: publicar un cambio tarda porque se regeneran demasiadas páginas. Siguiente paso: generar esas rutas cuando se piden.
- Aviso: la zona con cuentas crece hasta ser el producto. Siguiente paso: separarla en una aplicación.

## Combina con
- `alojamiento/cloudflare.md`: páginas cerca de quien lee.
- `persistencia/sqlite.md`: si hay pocos datos propios; con contenido en archivos no hace falta base.

## Errores comunes
- Hacer interactiva toda la página y perder la ventaja.
- Añadir servidor y base de datos para contenido que cambia pocas veces.

## Fuentes
- Astro, Why Astro?: https://docs.astro.build/en/concepts/why-astro/ (consultado el 2026-12-23)
- Astro, Islands architecture: https://docs.astro.build/en/concepts/islands/ (consultado el 2026-12-23)
- Astro, On-demand rendering: https://docs.astro.build/en/guides/on-demand-rendering/ (consultado el 2026-12-23)
