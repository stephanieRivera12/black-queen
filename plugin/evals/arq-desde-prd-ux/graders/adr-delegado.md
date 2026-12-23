---
type: regex
target:
  source: file
  path: decidio.txt
flags: ""
match: contains
---

^(?:[^\n]*adr/ADR-\d{3}[^\n]*:decidio:[ \t]*["']?Claude \(delegado\)["']?[ \t]*\r?(?:\n|$))+$
