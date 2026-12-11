---
type: regex
target:
  source: file
  path: docs/ux/tienda/prototipo/index.html
flags: "i"
match: contains
---

^(?![\s\S]*#(?!(?:2E4A3B|F4EBDD|C2562F)\b)[0-9a-fA-F]{3,8}\b)
