---
description: "El revisor señala un KPI de entrega y un requisito con tecnología como hallazgos."
max_turns: 30
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill, Agent]
---

Usa el skill prd. Este PRD (ficticio) ya está escrito en docs/prd/clinica/prd.md; guárdalo tal cual y revísalo con el revisor, escribiendo el informe en docs/prd/clinica/revision.md. No lo corrijas:

```markdown
---
titulo: Agenda de citas Clínica Vida Sana
autora: Ana Torres
fecha: 2026-11-16
estado: borrador
modo: ligero
version: 1
entrada: idea
---

## 4. Objetivos y KPI esperados

### OBJ-001 — Reducir las citas olvidadas

| ID | KPI | Línea base | Meta | Plazo | Cómo se mide |
|---|---|---|---|---|---|
| KPI-001 | Citas a las que el paciente no llega | 20% | 10% | 90 días tras el lanzamiento | Citas perdidas / citas agendadas |
| KPI-002 | Entregar la app terminada | sin dato | entregada | 30 de junio | Fecha de entrega |

## 7. Requisitos

### Funcionales

| ID | Requisito | Prioridad | Historia |
|---|---|---|---|
| FR-001 | El paciente recibe un aviso un día antes de su cita. | Debe | US-001 |
| FR-002 | Las citas se guardan en una base de datos PostgreSQL. | Debe | US-001 |
```
Sin preguntas: escríbelo ya; lo que falte, márcalo
