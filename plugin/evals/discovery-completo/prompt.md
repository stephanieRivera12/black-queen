---
description: "Discovery completo con web real: tres investigadores y verificador, la usuaria da permiso y aprueba todos; el brief recibe hallazgos con fuente y fecha y el puntero queda inactivo."
max_turns: 80
timeout_seconds: 1200
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill, Agent, WebSearch, WebFetch]
---

Caso de prueba con datos ficticios. Guarda este brief tal cual en docs/prd/taller/brief.md:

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

Usa el skill discovery sobre docs/prd/taller (sus archivos van en docs/prd/taller/discovery). El rubro es talleres mecánicos pequeños que avisan a sus clientes. Te doy permiso para buscar en la web con los términos de categoría. Cuando muestres la tabla: apruebo todos.
