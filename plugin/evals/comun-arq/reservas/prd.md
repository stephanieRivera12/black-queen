---
titulo: Turnos de Cancha Las Acacias
autora: Ana Torres
fecha: 2026-12-01
estado: aprobado
modo: ligero
version: 1
entrada: idea
---

## 1. Resumen

Una web para que la gente reserve un turno de cancha y pague una seña, y para que quien administra vea la agenda. Ahora importa porque las reservas por mensaje se pisan.

## 2. Problema y contexto

### Problema

Las reservas llegan por mensaje y dos grupos terminan con el mismo turno. Además muchos no se presentan y nadie había pagado nada.

### Evidencia

En octubre de 2026 la administración anotó cuatro turnos dobles. Es un solo mes.

### Por qué ahora

La temporada alta empieza en tres meses.

## 3. Usuarios y propuesta de valor

### SEG-001 — Quien reserva

- **Quién:** Personas que alquilan la cancha para jugar.
- **Para qué:** Asegurar un horario.
- **Cómo lo hace hoy:** Escribe un mensaje y espera respuesta.
- **Cómo lo resolvemos:** Elige un turno libre y paga la seña en el momento.
- **Qué cambia:** Sabe al instante que el turno es suyo.
- **Alternativas:** Llamar por teléfono.

**Propuesta de valor:** Tu turno asegurado sin esperar respuesta.

## 4. Objetivos y KPI esperados

### OBJ-001 — Que no haya turnos dobles

Por qué importa: cada turno doble pierde un cliente.
Segmentos: SEG-001

| ID | KPI | Línea base | Objetivo | Plazo | Cómo se mide |
|---|---|---|---|---|---|
| KPI-001 | Turnos dobles por mes | 4 | 0 | 3 meses | Registro de la administración |

### Métricas de guarda

| ID | Métrica | Límite |
|---|---|---|
| GUA-001 | Personas que abandonan al pagar | No supera el 30% |

## 5. Alcance

### Dentro de la primera versión

- Ver turnos libres
- Reservar un turno y pagar la seña
- Ver la agenda

### No-objetivos

| ID | Qué queda fuera | Por qué |
|---|---|---|
| NG-001 | Torneos y rankings | No resuelven los turnos dobles |

**Apetito:** 6 semanas · Si no alcanza, se recorta alcance; no se extiende el plazo.

### Orden de recorte

- **Nunca se corta:** Reservar un turno y pagar la seña
- **Se corta primero:** Ver la agenda
- **Puede salir en versión reducida:** Ver turnos libres

### Rabbit holes

- Construir un cobro propio en lugar de usar una pasarela.

## 6. Historias de usuario

### US-001 — Reservar un turno (P1)

Como jugadora, quiero reservar un turno libre y pagar la seña, para asegurarlo.

Segmento: SEG-001 · Objetivo: OBJ-001
Por qué esta prioridad: es el motivo del producto.

Criterios de aceptación:
- **CA-1** Dado que un turno está libre, cuando la persona lo elige y paga la seña, entonces queda reservado a su nombre.
- **CA-2** Dado que un turno ya está reservado, cuando otra persona intenta reservarlo, entonces ve que no está disponible.

## 7. Requisitos

### Funcionales

| ID | Requisito | Historia |
|---|---|---|
| FR-001 | El sistema debe mostrar los turnos libres de cada día. | US-001 |
| FR-002 | Cuando la persona elige un turno, el sistema debe cobrar una seña del 30 % con una pasarela de pagos y marcarlo como reservado. | US-001 |

### No funcionales

| ID | Categoría | Requisito |
|---|---|---|
| NFR-001 | disponibilidad | El sistema debe impedir que un mismo turno quede reservado dos veces. |
| NFR-002 | seguridad | El sistema debe evitar guardar datos de tarjetas. |

## 8. Supuestos, riesgos y preguntas abiertas

| ID | Riesgo | Supuesto | Cómo se valida | Afecta a |
|---|---|---|---|---|
| SUP-001 | valor | Quien juega acepta pagar una seña en línea | Probar un mes con turnos reales | OBJ-001, KPI-001 |

## Historial de cambios

| Versión | Fecha | Quién | Qué cambió | IDs | Origen | Reaprobado |
|---|---|---|---|---|---|---|
| 1 | 2026-12-01 | Ana Torres | Creación del PRD | — | prd | 2026-12-01 |
