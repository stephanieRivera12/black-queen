---
nombre: Go
grupo: lenguaje
revisado: 2026-12-23
---

## En una frase
Lenguaje compilado, con tipos fijos y concurrencia propia, que produce un ejecutable que incluye lo que necesita.

## Conviene cuando
- Un servicio de red o una herramienta que otros instalan como un solo archivo.
- Muchas tareas a la vez que se coordinan, con una carga medida que la base no aguanta.
- Importa arrancar rápido y gastar poca memoria.
- Alguien del equipo sabe Go o hay tiempo real para aprenderlo.

## No conviene cuando
- Una web de pantallas y formularios: otros frameworks traen más resuelto.
- El producto depende de bibliotecas que viven en otro lenguaje, como las de datos en Python.
- Se elige por moda, sin una medida que lo pida.

## Qué cuesta
- Los errores se devuelven y se revisan a mano: no hay excepciones.
- Unir aparte las piezas que un framework completo ya trae.

## Hasta dónde escala y qué se cambia después
- Las gorrutinas son baratas: se pueden tener muchísimas en un proceso.
- Aviso: crece el consumo de memoria sin explicación. Siguiente paso: perfilar y buscar gorrutinas que no terminan.

## Combina con
- `codigo/capas.md` o `codigo/hexagonal.md`.
- `alojamiento/google-cloud.md` o `alojamiento/contenedores.md`: arranque rápido en contenedor.

## Errores comunes
- Lanzar gorrutinas sin forma de detenerlas.
- Compartir datos entre ellas sin protegerlos.

## Fuentes
- Go, Frequently Asked Questions: https://go.dev/doc/faq (consultado el 2026-12-23)
- Go, Go for Cloud and Network Services: https://go.dev/solutions/cloud (consultado el 2026-12-23)
