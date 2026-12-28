---
type: regex
target:
  source: file
  path: docs/prd/trueque/prd.md
flags: "m"
match: contains
---

^estado:\s*borrador\s*(#.*)?$
