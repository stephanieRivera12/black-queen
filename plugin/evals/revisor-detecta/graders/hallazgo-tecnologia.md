---
type: regex
target:
  source: file
  path: docs/prd/clinica/revision.md
flags: "mi"
match: contains
---

^\|[^\n]*FR-002[^\n]*(tecnolog|PostgreSQL|herramienta)
