---
type: regex
target:
  source: file
  path: docs/prd/laboratorio/prd.md
flags: "m"
match: contains
---

^\|\s*RES-001\s*\|[^\n|]*ISO-9999[^\n|]*\|\s*[^\n|\s][^\n|]*\|\s*$
