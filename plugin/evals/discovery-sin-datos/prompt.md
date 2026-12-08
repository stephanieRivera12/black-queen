---
description: "Con un rubro sin datos públicos, los investigadores dicen que no hay datos y el brief no recibe nada inventado."
max_turns: 80
timeout_seconds: 1200
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill, Agent, WebSearch, WebFetch]
---

Caso de prueba con datos ficticios. Guarda este brief tal cual en docs/prd/rarito/brief.md:

```markdown
# Brief: Relojes de arena submarinos

Entrada: idea · Modo: ligero · Autora: Ana Torres · Fecha: 2026-12-07

## 1. Resumen

**Se sabe:**
- B-001 — Un servicio de reparación de relojes de arena para clubes de ajedrez submarino (Fuente: texto de la usuaria)

**Falta:**
- Cuántos clubes lo necesitan

## 2. Problema y contexto

**Se sabe:**
- B-002 — Los relojes de arena de los clubes se rompen con la presión del agua (Fuente: texto de la usuaria)

**Falta:**
- Magnitud del dolor con fuente externa

## 11. Mercado y competencia

**Se sabe:**
- Nada todavía.

**Falta:**
- Alternativas que usan hoy los clubes
```

Usa el skill discovery sobre docs/prd/rarito (sus archivos van en docs/prd/rarito/discovery). El rubro es reparación de relojes de arena para clubes de ajedrez submarino. Te doy permiso para buscar en la web con los términos de categoría. Cuando muestres la tabla: apruebo todos.
