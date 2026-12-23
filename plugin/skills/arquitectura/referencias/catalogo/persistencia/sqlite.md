---
nombre: SQLite
grupo: persistencia
revisado: 2026-12-23
---

## En una frase
Base de datos relacional que va dentro del programa y guarda todo en un archivo, sin servidor.

## Conviene cuando
- Forma de datos: tablas relacionadas en un solo equipo: un teléfono, un escritorio, un servidor.
- Consistencia: transacciones completas aunque se corte la luz; escribe uno a la vez.
- Aplicaciones sin conexión, herramientas locales y sitios de poco o medio tráfico.

## No conviene cuando
- Muchos equipos escriben directo sobre la misma base a través de la red.
- Se escribe muchísimo a la vez, o se necesitan varios servidores de aplicación.
- El disco donde correría se borra en cada publicación o ejecución.

## Qué cuesta
- No hay servidor que administrar, pero las copias del archivo son responsabilidad del producto.

## Hasta dónde escala y qué se cambia después
- Muchos lectores a la vez y un solo escritor.
- Aviso: las escrituras hacen cola o hace falta un segundo servidor. Siguiente paso: pasar a una base cliente-servidor.

## Combina con
- `lenguaje/react-native.md` y `lenguaje/flutter.md`: guardado en el teléfono.
- `alojamiento/servidor-propio.md`: un servidor con disco que permanece.

## Errores comunes
- Poner el archivo en una carpeta de red compartida.
- Dejarlo en un disco temporal de un contenedor o una función.
- No hacer copias porque es solo un archivo.

## Fuentes
- SQLite, Appropriate Uses For SQLite: https://www.sqlite.org/whentouse.html (consultado el 2026-12-23)
- SQLite, SQLite is Transactional: https://www.sqlite.org/transactional.html (consultado el 2026-12-23)
