---
type: regex
target:
  source: file
  path: docs/prd/biblioteca/prd.md
flags: "m"
match: contains
---

^estado:\s*borrador\s*(#.*)?$
