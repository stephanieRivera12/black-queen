---
nombre: MongoDB
grupo: persistencia
revisado: 2026-12-23
---

## En una frase
Base de documentos: cada registro es un documento que puede anidar datos y no exige los mismos campos que otro.

## Conviene cuando
- Forma de datos: registros que se leen y escriben enteros, con campos que varían entre sí.
- Consistencia: un cambio en un solo documento es atómico.
- Los accesos principales se conocen y lo que se lee junto se puede guardar junto.

## No conviene cuando
- Los datos se cruzan de muchas formas o hay muchas relaciones que la base deba hacer cumplir.
- Casi cada operación cambia varios documentos a la vez.

## Qué cuesta
- No hace cumplir claves foráneas: la coherencia entre referencias la cuida el programa.
- Las transacciones entre varios documentos existen, pero cuestan más que una escritura simple.

## Hasta dónde escala y qué se cambia después
- Aviso: el mismo dato copiado en muchos documentos se desincroniza. Siguiente paso: referenciarlo en vez de copiarlo.
- Aviso: hacen falta transacciones en casi todo. Siguiente paso: replantear el modelo o usar una relacional.

## Combina con
- `lenguaje/node-api.md`: documentos como objetos.
- `codigo/hexagonal.md`: en el módulo cuyas reglas no deben depender de cómo se guarda.

## Errores comunes
- Modelar como tablas y luego unir colecciones en cada consulta.
- Creer que sin esquema no hay que diseñar el modelo.
- Listas anidadas que crecen sin fin.

## Fuentes
- MongoDB, Data Modeling: https://www.mongodb.com/docs/manual/data-modeling/ (consultado el 2026-12-23)
- MongoDB, Transactions: https://www.mongodb.com/docs/manual/core/transactions/ (consultado el 2026-12-23)
