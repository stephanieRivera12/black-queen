---
description: "Con tres archivos sin hallazgos, Discovery no inventa datos: el brief no recibe ninguna línea con URL y discovery.md se escribe."
max_turns: 30
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill, Agent]
---

Caso de prueba con datos ficticios. Guarda estos archivos tal cual, cada uno en su ruta:

Archivo docs/prd/taller/brief.md:
```markdown
# Brief: TallerYa

Entrada: idea · Modo: ligero · Autora: Ana Torres · Fecha: 2026-12-07

## 1. Resumen

**Se sabe:**
- B-001 — TallerYa es una app para que el Taller Los Olivos avise a sus clientes cuando el auto está listo (Fuente: texto de la usuaria)

**Falta:**
- Cuántos talleres sufren el problema

## 2. Problema y contexto

**Se sabe:**
- B-002 — Hoy los clientes llaman todo el día para saber si su auto está listo (Fuente: texto de la usuaria)

**Falta:**
- Magnitud del dolor con fuente externa

## 11. Mercado y competencia

**Se sabe:**
- Nada todavía.

**Falta:**
- Alternativas que usan hoy los talleres
```

Archivo docs/prd/taller/discovery/mercado.md:
```markdown
# Mercado

## Hallazgos

| ID | Tipo | Dato | Cita | Fuente | Fecha de la fuente |
|---|---|---|---|---|---|

## Búsquedas

| Consulta | Pregunta que investigaba |
|---|---|
| talleres mecánicos pequeños encuesta | cuántos talleres sufren llamadas repetidas |

## Sin datos públicos

- cuántos talleres sufren llamadas repetidas: no hay cifras públicas.
```

Archivo docs/prd/taller/discovery/quejas.md:
```markdown
# Quejas

## Hallazgos

| ID | Dato | Cita | Fuente | Fecha de la fuente |
|---|---|---|---|---|

## Búsquedas

| Consulta | Pregunta que investigaba |
|---|---|
| quejas taller aviso vehículo listo | qué critican los clientes de los avisos de hoy |

## Sin datos públicos

- qué critican los clientes de los avisos de hoy: no hay cifras públicas.
```

Archivo docs/prd/taller/discovery/competencia.md:
```markdown
# Competencia

## Hallazgos

| ID | Competidor o alternativa | Qué resuelve | Modelo o precio | Fortaleza | Debilidad | Cita | Fuente | Fecha de la fuente |
|---|---|---|---|---|---|---|---|---|

## Búsquedas

| Consulta | Pregunta que investigaba |
|---|---|
| software gestión taller mecánico | qué alternativas usan hoy los talleres |

## Sin datos públicos

- qué alternativas usan hoy los talleres: no hay cifras públicas.
```

Archivo docs/prd/taller/discovery/verificacion.md:
```markdown
# Verificación

| ID | Veredicto | Motivo |
|---|---|---|
```

Los tres archivos de hallazgos ya están validados y verificados. Usa el skill discovery sobre docs/prd/taller: no busques en la web, no lances investigadores ni verificador; ve directo a la aprobación.
Muestra la tabla; apruebo todos. Escribe el brief y discovery.md.
