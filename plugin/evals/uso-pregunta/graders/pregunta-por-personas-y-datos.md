---
type: regex
target: last_message
flags: "i"
match: contains
---

^(?=[\s\S]*¿[^?]*cuánt[oa]s?\s+(?:[^\s?]+\s+){0,1}(?:personas|gente|vecinos|usuarios))(?=[\s\S]*¿[^?]*cuánt[oa]s?\s+(?:[^\s?]+\s+){0,1}(?:cosas|datos|libros|apartados|reservas|préstamos))
