---
type: regex
target:
  source: file
  path: docs/prd/huerto/prd.md
flags: "mi"
match: not_contains
---

^\|\s*SUP-\d{3}\s*\|[^|\n]*\|[^|\n]*[^\d.,|\n-](?!(?:2[.,]5|0[.,]1|200|2[.,]2)(?!\d|[.,]\d))\d[^|\n]*\|[^|\n]*\|[^|\n]*(?:rendimiento|accesibilidad|compatibilidad|uso esperado)
