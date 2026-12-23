---
type: regex
target:
  source: file
  path: docs/arquitectura/reservas/funcionalidades/F-001-reservar-turno/ficha.md
flags: "im"
match: not_contains
---

^(?![^\n]*POR ACLARAR)(?=[^\n]*(?:pago|cobro|pasarela|tarjeta|seña))(?=[^\n]*(?:rechaz|abandon|(?:pago|cobro)[^\n|]{0,30}?(?:fall|no (?:pasa|sale|se (?:completa|aprueba|confirma|logra)))|fall\w* (?:el )?(?:pago|cobro)|no (?:pasa|se completa) el (?:pago|cobro)))[^\n]*(?:reintent|(?:intent|prob|pagar)[^\n|]{0,25}?(?:otra vez|de nuevo|nuevamente)|(?:volver|vuelve|puede volver) a (?:intentar|probar|pagar)|apart|retien|retenid|liber|devuel|devolv|reembols|(?:le|les) (?:env[ií]|mand|notific|avis)\w*[^\n|]{0,30}?(?:correo|mensaje|sms|whatsapp|aviso)|(?:env[ií]|mand|notific|avis)\w*[^\n|]{0,40}?(?:al|a la) (?:cliente|persona|usuari|jugador)|(?:por|un) (?:correo|sms|whatsapp))
