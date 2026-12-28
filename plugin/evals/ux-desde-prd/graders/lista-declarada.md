---
type: regex
target:
  source: file
  path: docs/ux/taller/entrada.md
flags: "m"
match: contains
---

^\| *`?L-\d{3}`? *\|(?:[^|\n]*\|){3} *`?(?:cargar-mas|paginas|automatico)`? *\|
