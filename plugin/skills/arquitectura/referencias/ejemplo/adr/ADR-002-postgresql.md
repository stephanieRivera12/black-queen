---
id: ADR-002
estado: aceptado
fecha: 2026-12-22
decidio: Ana Torres
responde_a: FR-003, FR-008, NFR-001, NFR-003
---

# ADR-002 — PostgreSQL

## Contexto

Cada negocio tiene clientes y cada cliente tiene recordatorios. Un negocio solo puede ver lo suyo. Cuando un cliente lo pide, sus datos se borran en 30 días como máximo.

El proceso de envío busca cada pocos minutos los recordatorios que ya tocan. No debe mandar dos veces el mismo, ni mandar uno que se acaba de cancelar.

## Opciones

| Opción | Qué se gana | Qué se pierde |
|---|---|---|
| PostgreSQL | Relaciones claras entre negocio, cliente y recordatorio. Borra en cascada y deja que un solo proceso tome cada envío pendiente | Hay que tener un servidor de base de datos o contratarlo |
| SQLite | Un solo archivo, sin servidor | Solo escribe uno a la vez: la web y el proceso de envío harían turnos |
| MongoDB | Guarda documentos sin definir antes su forma | Las relaciones y el borrado completo de un cliente quedan a cargo del código |

## Decisión

PostgreSQL. La tabla de recordatorios hace también de cola de envíos, sin un sistema de colas aparte.

## Qué cambia para el producto

- El borrado de un cliente incluye sus recordatorios en una sola operación.
- Cancelar al marcar un pago y enviar no se pisan entre sí.
- Se suma el costo de mantener la base de datos y sus copias.

## Consecuencias

A favor:
- Una sola cosa que respaldar y restaurar.
- Las reglas de los datos se comprueban en la base, además de en el código.

En contra:
- Las copias de seguridad guardan datos ya borrados. Su conservación tiene que caber en los 30 días.
- Si el volumen de envíos crece mucho, habrá que añadir una cola aparte.
