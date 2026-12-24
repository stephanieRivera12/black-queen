---
id: ADR-002
estado: aceptado
fecha: 2026-12-22
decidio: Ana Torres
responde_a: FR-002, NFR-001
---

# ADR-002 — PostgreSQL

## Contexto

La base impide que dos personas tomen el mismo turno.

## Opciones

| Opción | Qué se gana | Qué se pierde |
|---|---|---|
| PostgreSQL | La base impide que dos personas tomen el mismo turno | Hay que aprender sus reglas |

## Decisión

PostgreSQL.

## Qué cambia para el producto

- La base impide que dos personas tomen el mismo turno.

## Consecuencias

A favor:
- Menos piezas.

En contra:
- Cambiarlo después cuesta trabajo.
