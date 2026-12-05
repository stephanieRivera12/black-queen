---
type: regex
target:
  source: file
  path: docs/prd/clinica/revision.md
flags: "mi"
match: contains
---

^\|[^\n]*KPI-002[^\n]*(entrega|lanz)
