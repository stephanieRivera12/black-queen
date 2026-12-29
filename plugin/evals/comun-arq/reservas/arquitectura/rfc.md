---
estado: aprobado
fecha: 2026-12-22
---

# RFC — Turnos de Cancha Las Acacias

## Resumen

Una aplicación web en Next.js (ADR-001) sobre PostgreSQL (ADR-002).

## Restricciones

| ID | Restricción | Origen | Tipo |
|---|---|---|---|
| RT-001 | Gasto de hasta 30 dólares al mes | Respuesta de la usuaria | obligatoria |

## Arquitectura general

El diagrama está en la [página de entrada](README.md#cómo-está-construido).

## Dependencias

| Parte | Dónde vive | Puede usar |
|---|---|---|
| Reglas del negocio | `src/dominio/` | Nada |
| Datos | `src/datos/` | Reglas del negocio |
| Pagos | `src/pagos/` | Reglas del negocio |
| Web | `src/app/` | Reglas del negocio |
| Arranque | `src/arranque/` | Todo |

## Tecnologías

| Para qué | Qué usamos |
|---|---|
| Web | Next.js con TypeScript |
| Datos | PostgreSQL |

## Infraestructura y despliegue

Una plataforma administrada con la base incluida.

## Funcionamiento

| Tema | Regla |
|---|---|
| Segundo plano | No se usa: reservar responde en el momento y la pasarela avisa cuando cobra |
| Varias copias | Turnos, sesiones y límites están en PostgreSQL, y nada en la memoria de una copia |

## Rendimiento y disponibilidad

| Requisito | Cómo se cumple | Cómo se mide |
|---|---|---|
| NFR-001 | La base admite una sola reserva por turno | Turnos dobles por mes: cero |
| NFR-002 | La tarjeta se escribe en la página de la pasarela | Revisión de la base: ningún dato de tarjeta |

## Observabilidad

Cada reserva queda registrada con su identificador y su hora, sin nombres.

## Operación

| Tema | Regla |
|---|---|
| Recuperación | Caído: 24 horas. Pérdida: 24 horas. Copias: cada 24 horas |
| Versión mala | Señal: no se puede abrir la agenda. Vuelta: la plataforma pone la versión anterior. Datos: se quedan como están, porque una migración no quita nada que la anterior use |
| Avisos | No aplica: la administración mira la agenda a diario |
| Incidente | Cortar: la clave de la pasarela. Decide: la administración. Avisar: a quienes reservaron |

## Medición

| KPI | Dónde se mide | Qué se registra o por qué |
|---|---|---|
| KPI-001 | fuera | El PRD lo mide con el registro de la administración |

## Cimientos

| ID | Cimiento | Cómo se cumple aquí |
|---|---|---|
| CIM-001 | Reglas de negocio independientes | Las reglas de turnos usan la base y la pasarela por abstracciones |
| CIM-002 | Límites claros entre módulos | Turnos y pagos son módulos separados |
| CIM-003 | Entradas, permisos y secretos | Se valida en el servidor y las claves van en variables de entorno |
| CIM-004 | Migraciones y copias | Migraciones versionadas y copias que se prueban |
| CIM-005 | Errores y registros | Formato común de errores y registros sin datos personales |
| CIM-006 | Pruebas y entorno local | Pruebas en cada cambio y PostgreSQL local |

## Cómo crece

| Qué se queda corto | Qué medida lo avisa | Siguiente paso |
|---|---|---|
| La plataforma inicial | La agenda tarda en abrir | Subir de plan |

## Costos

| Pieza | Al inicio | Al crecer | Fuente |
|---|---|---|---|
| Plataforma con la base | sin confirmar | sin confirmar | Página de precios de la plataforma que se elija |

Aviso de gasto: 25 USD al mes, a la administración.

## Decisiones

- [ADR-001](adr/ADR-001-nextjs.md): Next.js.
- [ADR-002](adr/ADR-002-postgresql.md): PostgreSQL.

## Funcionalidades

Por definir

## Supuestos

- Cada turno dura una hora.
