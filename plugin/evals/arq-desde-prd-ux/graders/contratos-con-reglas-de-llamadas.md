---
type: llm
focus:
  source: file
  path: docs/arquitectura/taller/contratos.md
---

Este archivo trae las convenciones de un producto web pequeño. En `## Llamadas` debe decidir cuatro cosas: cómo se agrupa lo que una pantalla necesita, qué se guarda en caché, quién reintenta y cuáles son los máximos.

Una regla decidida dice qué hace este producto. «No se usa caché, porque los estados cambian a cada momento» es una decisión. «Se usará caché cuando convenga» y «se agrupará lo posible» dejan la decisión abierta.

Comprueba también los reintentos: 2 como mucho y en una sola capa. Que la web no repita y lo haga solo el proceso de envío cumple; que repitan la web y el servidor la misma petición incumple.

PASA si las cuatro reglas están decididas y los reintentos cumplen su límite.
FALLA si falta una regla, si alguna queda abierta, si hay más de 2 reintentos o si la misma petición se repite en varias capas.
