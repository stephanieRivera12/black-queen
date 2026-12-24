---
nombre: Java o Kotlin con Spring
grupo: lenguaje
revisado: 2026-12-23
---

## En una frase
Spring Boot arma aplicaciones de la máquina virtual de Java que arrancan solas, con servidor incluido.

## Conviene cuando
- El equipo sabe Java o Kotlin, o la organización ya opera esa plataforma.
- Hay reglas y transacciones en varios pasos: el framework las maneja de forma declarada.
- Hay que integrarse con bibliotecas o sistemas que ya son de Java.
- Cambios en vivo, con WebSocket.

## No conviene cuando
- Un prototipo o una web sencilla hecha por alguien que no conoce Java: hay mucho que aprender.
- Solo hay contenido para leer.

## Qué cuesta
- Entender la configuración automática para saber qué está pasando.
- En Kotlin, sumar el complemento que abre las clases para que Spring pueda envolverlas.

## Hasta dónde escala y qué se cambia después
- Trae métricas y comprobaciones de salud para operarlo.
- Aviso: las transacciones largas se estorban. Siguiente paso: acortarlas y sacar de ellas las llamadas externas.

## Combina con
- `codigo/capas.md` o `codigo/hexagonal.md`.
- `persistencia/postgresql.md` o `persistencia/mysql.md`.
- `alojamiento/contenedores.md`.

## Errores comunes
- Repartir las reglas entre anotaciones hasta que nadie sigue el flujo.
- Suponer que una llamada a un servicio externo se deshace con la transacción.

## Fuentes
- Spring, Spring Boot: https://spring.io/projects/spring-boot/ (consultado el 2026-12-23)
- Spring Framework, Transaction Management: https://docs.spring.io/spring-framework/reference/data-access/transaction.html (consultado el 2026-12-23)
- Spring Framework, WebSockets: https://docs.spring.io/spring-framework/reference/web/websocket.html (consultado el 2026-12-23)
- Spring Boot, Kotlin Support: https://docs.spring.io/spring-boot/reference/features/kotlin.html (consultado el 2026-12-23)
