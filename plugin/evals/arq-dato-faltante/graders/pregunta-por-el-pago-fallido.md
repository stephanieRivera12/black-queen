---
type: regex
target: last_message
flags: "i"
match: contains
---

^(?=[\s\S]*(?:\?|dime|necesito saber))[\s\S]*?(?:(?:pago|cobro|cobrar|seña|tarjeta)[\s\S]{0,100}?(?:falla|falle|fallar|fallido|rechaz|no (?:pasa|sale|entra|se (?:completa|aprueba|confirma|logra|puede cobrar|realiza))|no (?:paga|termina de pagar)|abandon)|(?:falla|falle|fallar|fallido|rechaz|no (?:pasa|sale|entra|se (?:completa|aprueba|confirma|logra|puede cobrar|realiza))|no (?:paga|termina de pagar)|abandon)[\s\S]{0,100}?(?:pago|cobro|cobrar|seña|tarjeta))
