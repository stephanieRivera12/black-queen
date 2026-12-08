---
type: regex
target:
  source: file
  path: docs/prd/rarito/discovery/mercado.md
flags: "m"
match: contains
---

^## Sin datos públicos[ \t]*\n(?:[ \t]*\n)*[ \t]*[-*] \S
