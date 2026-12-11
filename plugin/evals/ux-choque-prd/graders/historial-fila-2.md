---
type: regex
target:
  source: file
  path: docs/prd/taller/prd.md
flags: "m"
match: contains
---

^\| 2 \| \d{4}-\d{2}-\d{2} \| [^|\n]+ \| [^|\n]*\b[Dd]e\b[^|\n]*\ba\b[^|\n]* \| [^|\n]* \| ux \|\s*\|\s*$
