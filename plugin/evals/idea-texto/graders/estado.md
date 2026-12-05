---
type: regex
target:
  source: file
  path: docs/prd/panaderia/prd.md
flags: "m"
match: contains
---

^estado: (borrador|en-revision)$
