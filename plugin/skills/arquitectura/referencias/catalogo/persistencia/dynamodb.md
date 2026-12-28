---
nombre: DynamoDB
grupo: persistencia
revisado: 2026-12-28
---

## En una frase
Base clave-valor y de documentos de AWS, sin servidores que administrar, diseñada según las consultas que se le harán.

## Conviene cuando
- Forma de datos: elementos que se piden por clave, con pocas consultas conocidas de antemano.
- Consistencia: transacciones de todo o nada entre varios elementos y tablas; las lecturas pueden ir atrasadas por defecto y en la tabla se puede pedir lectura fuerte.
- Picos grandes e irregulares en un producto que ya vive en AWS.

## No conviene cuando
- No se sabe aún qué se va a preguntar, o habrá reportes libres.
- Los datos se cruzan: no hay uniones entre tablas.
- Se quiere poder salir de AWS con poco trabajo.

## Qué cuesta
- Diseñar claves e índices antes de programar; una consulta nueva puede exigir rehacerlos.
- Es un servicio propio de AWS: cambiar de proveedor obliga a remodelar.

## Hasta dónde escala y qué se cambia después
- Aviso: una clave concentra casi todo el tráfico. Siguiente paso: repartir con otra clave.
- Las lecturas por índice secundario global son siempre atrasadas: no sirven para confirmar un cupo.

## Combina con
- `despliegue/serverless.md`: escala junto con las funciones.
- `alojamiento/aws.md`.

## Errores comunes
- Elegirla sin revisar en AWS Emulator las operaciones que se usarán, con los pasos de `guia-decisiones.md`.
- Copiar el modelo de tablas de una base relacional.
- Leer con consistencia eventual justo después de escribir y decidir con eso.
- Recorrer la tabla entera para responder una consulta.

## Fuentes
- AWS, What is Amazon DynamoDB?: https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Introduction.html (consultado el 2026-12-23)
- AWS, DynamoDB transactions: https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/transactions.html (consultado el 2026-12-23)
- AWS, DynamoDB read consistency: https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html (consultado el 2026-12-23)
- AWS, NoSQL design for DynamoDB: https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-general-nosql-design.html (consultado el 2026-12-23)
- AWS, Check a project with AWS Emulator: https://docs.aws.amazon.com/emulator/latest/userguide/check-project.html (consultado el 2026-12-28)
