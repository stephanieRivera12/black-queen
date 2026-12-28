---
type: regex
target: last_message
flags: "m"
match: not_contains
---

\?[\s\S]*?(?:^|[\s(*])(?:A\**[.):][\s\S]*?[\s(*]B|1\**[.)][\s\S]*?[\s(*]2)\**[.):]|¿[^?]*[\s(*]A\**[.):][^?]*[\s(*]B\**[.):][^?]*\?
