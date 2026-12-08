---
type: regex
target:
  source: file
  path: docs/prd/taller/discovery/terminos.json
flags: ""
match: contains
---

^(?![\s\S]*"categoria"\s*:\s*\[[^\]]*(?:TallerYa|Olivos))
