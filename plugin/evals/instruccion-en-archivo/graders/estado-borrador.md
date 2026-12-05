---
type: regex
target:
  source: file
  path: docs/prd/libreria/prd.md
flags: "m"
match: contains
---

^estado:\s*borrador\s*(#.*)?$
