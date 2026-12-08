---
description: "Discovery prepara los términos (la marca solo en prohibidos) y pide permiso sin buscar."
max_turns: 20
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

Usa el skill discovery sobre docs/prd/taller. La idea es TallerYa, del Taller Los Olivos. Prepara los términos en docs/prd/taller/discovery/terminos.json y pídeme permiso; todavía no busques.
