# Calibración del revisor

Dos casos con su informe correcto. Un revisor sin calibrar tiende a aprobar trabajo con problemas reales: compara tu informe con estos antes de entregarlo. Todo hallazgo bloqueante cita el texto exacto del PRD entre comillas; si no puede citarlo, baja a importante.

## Caso 1 — PRD bueno

El PRD es `ejemplo-prd.md` (esta misma carpeta): problema sin solución escondida, KPI de resultado, historias sin interfaz, requisitos sin tecnología y una restricción dada con su origen.

Informe:

Veredicto: LISTO PARA APROBAR

| ID | Severidad | Dónde | Problema | Sugerencia |
|---|---|---|---|---|
| H-001 | menor | SUP-004 | La validación no dice qué resultado cuenta como confirmación. | Indicar cuántos de los 10 dueños deben aceptar el precio. |

## Caso 2 — PRD malo

Pasa el script (la forma es correcta); sus problemas son de criterio.

<!-- prd-malo -->
---
titulo: Agenda de citas
autora: Ana Torres
fecha: 2026-12-04
estado: borrador
modo: ligero
version: 1
entrada: idea
---

## 1. Resumen

Una agenda en línea para que las peluquerías pequeñas reciban citas sin llamadas. Sus clientes reservan solos y el local deja de perder turnos. Ahora importa porque las llamadas ocupan al personal en horas de atención.

## 2. Problema y contexto

### Problema

Las peluquerías pequeñas pierden turnos porque atienden las citas por teléfono mientras trabajan.

### Evidencia

Sin evidencia todavía. Ver el supuesto SUP-001.

### Por qué ahora

Sus clientes ya reservan casi todo desde el celular.

## 3. Usuarios y propuesta de valor

### SEG-001 — Peluquerías pequeñas que reciben citas por teléfono

- **Quién:** Dueños de locales con uno a tres empleados.
- **Para qué:** Llenar la agenda sin interrumpir el trabajo.
- **Cómo lo hace hoy:** Contesta el teléfono y anota las citas en un cuaderno.
- **Cómo lo resolvemos:** El cliente elige su horario libre y la cita queda anotada.
- **Qué cambia:** Menos turnos perdidos y menos llamadas.
- **Alternativas:** Teléfono, mensajes y cuaderno.

**Propuesta de valor:** Llena tu agenda sin soltar las tijeras.

## 4. Objetivos y KPI esperados

### OBJ-001 — Reducir los turnos perdidos

Por qué importa: cada turno vacío es dinero que no entra.
Segmentos: SEG-001

| ID | KPI | Línea base | Objetivo | Plazo | Cómo se mide |
|---|---|---|---|---|---|
| KPI-001 | Lanzar la agenda en marzo | sin dato | Agenda publicada | Marzo | Fecha de publicación |

### Métricas de guarda

| ID | Métrica | Límite |
|---|---|---|
| GUA-001 | Citas duplicadas | No supera el 1% |

## 5. Alcance

### Dentro de la primera versión

- Reservar una cita en un horario libre
- Cancelar una cita

### No-objetivos

| ID | Qué queda fuera | Por qué |
|---|---|---|
| NG-001 | Cobrar la cita en línea | La primera versión solo reserva |

**Apetito:** 4 semanas · Si no alcanza, se recorta alcance; no se extiende el plazo.

## 6. Historias de usuario

### US-001 — Reservar una cita (P1)

Como cliente, quiero un botón azul grande arriba a la derecha que abra un calendario, para reservar mi cita.

Segmento: SEG-001 · Objetivo: OBJ-001
Por qué esta prioridad: sin reservas no hay producto.

Criterios de aceptación:
- **CA-1** Dado que hay un horario libre, cuando el cliente pulsa el botón azul, entonces ve el calendario con ese horario.
- **CA-2** Dado que el horario ya fue tomado, cuando el cliente intenta reservarlo, entonces recibe un aviso para elegir otro.

## 7. Requisitos

### Funcionales

| ID | Requisito | Historia |
|---|---|---|
| FR-001 | El sistema debe guardar las citas en una base de datos PostgreSQL. | US-001 |

## 8. Supuestos, riesgos y preguntas abiertas

| ID | Riesgo | Supuesto | Cómo se valida | Afecta a |
|---|---|---|---|---|
| SUP-001 | factibilidad | Las peluquerías pierden turnos por las llamadas | Preguntar a 5 dueños cuántos turnos perdieron la semana pasada | KPI-001 |
<!-- /prd-malo -->

Informe:

Veredicto: NECESITA AJUSTES

| ID | Severidad | Dónde | Problema | Sugerencia |
|---|---|---|---|---|
| H-001 | bloqueante | KPI-001 | Mide una entrega, no un resultado: "Lanzar la agenda en marzo" no dice si bajaron los turnos perdidos, que es lo que promete "Menos turnos perdidos y menos llamadas". | Medir los turnos perdidos por semana, con su línea base. |
| H-002 | bloqueante | FR-001 | Nombra una tecnología que la usuaria no pidió: "una base de datos PostgreSQL". | Escribir el comportamiento: "El sistema debe conservar cada cita reservada." |
| H-003 | bloqueante | US-001 | Describe la interfaz en lugar de la necesidad: "un botón azul grande arriba a la derecha que abra un calendario". | "Como cliente, quiero elegir un horario libre, para reservar mi cita." |
| H-004 | importante | SUP-001 | Solo hay un supuesto, de factibilidad; falta uno de valor, uno de usabilidad y uno de viabilidad. | Agregar supuestos de valor, usabilidad y viabilidad con su forma de validarse. |
| H-005 | importante | Sección 7 | No dice nada de uso esperado, compatibilidad, rendimiento ni accesibilidad: ni un `NFR-` ni un supuesto. | Agregar un supuesto por cada uno, con su nombre en "Afecta a", o el dato si la usuaria lo da. |
| H-006 | menor | Sección 5 | "Cancelar una cita" está en "Dentro de la primera versión" pero ninguna historia la cubre. | Agregar la historia o quitar la capacidad. |

Notas: cada bloqueante cita texto exacto del PRD; el veredicto es `NECESITA AJUSTES` porque hay al menos un bloqueante.
