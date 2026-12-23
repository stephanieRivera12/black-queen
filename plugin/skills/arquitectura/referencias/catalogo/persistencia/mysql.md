---
nombre: MySQL
grupo: persistencia
revisado: 2026-12-23
---

## En una frase
Base de datos relacional muy extendida; su motor por defecto, InnoDB, da transacciones y claves foráneas.

## Conviene cuando
- Forma de datos: tablas relacionadas.
- Consistencia: transacciones que se cumplen enteras y se recuperan tras una caída.
- El equipo, el producto existente o el alojamiento ya usan MySQL.

## No conviene cuando
- Producto nuevo sin nada de lo anterior y que necesita documentos o extensiones propias de PostgreSQL.
- La aplicación va entera en un dispositivo.

## Qué cuesta
- Un servidor que operar o un servicio administrado.
- Conocer el nivel de aislamiento por defecto, que es lectura repetible, al pensar la concurrencia.

## Hasta dónde escala y qué se cambia después
- Aviso: las lecturas saturan el servidor. Siguiente paso: réplicas de lectura.
- La réplica es asíncrona por defecto: puede mostrar un dato atrasado.

## Combina con
- `lenguaje/spring.md`, `lenguaje/django.md` y los demás de servidor.
- `persistencia/redis.md`: caché, solo con medida.

## Errores comunes
- Usar otro motor de tablas sin transacciones sin darse cuenta.
- Leer de una réplica justo después de escribir y dar el dato por actual.

## Fuentes
- MySQL, Introduction to InnoDB: https://dev.mysql.com/doc/refman/8.4/en/innodb-introduction.html (consultado el 2026-12-23)
- MySQL, Transaction Isolation Levels: https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html (consultado el 2026-12-23)
- MySQL, Replication: https://dev.mysql.com/doc/refman/8.4/en/replication.html (consultado el 2026-12-23)
