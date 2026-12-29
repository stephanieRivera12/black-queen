# Seguridad

- Todo pasa por HTTPS.
- El servidor valida cada entrada.

## Riesgos

| Riesgo | ¿Aplica? | Por qué | Control |
|---|---|---|---|
| A01, API1, API3, API5: ver o cambiar lo que no toca | Sí | La agenda es solo de la administración | El servidor comprueba la sesión en cada petición de la agenda |
| A02, A03, A04, API8: configuración, piezas ajenas y cifrado | Sí | Es una web pública con datos de personas | HTTPS, claves en variables de entorno, versiones fijas y contraseñas como huella lenta con sal |
| A05, A08, A10, API10: datos de fuera y errores | Sí | Llegan datos de la gente y de la pasarela | Consultas con parámetros, avisos de la pasarela con firma válida y todo o nada al guardar |
| A06, A07, A09, API2, API4, API6: abusos e ingresos | Sí | Alguien podría acaparar turnos o probar contraseñas | Límites de abajo y registro de los ingresos fallidos, sin nombres |
| API7, API9: direcciones ajenas y versiones olvidadas | No | Solo llama a la pasarela y hay una sola versión | — |

## Controles

| Tema | Regla |
|---|---|
| Intentos y ráfagas | 10 ingresos fallidos en 15 minutos y 60 peticiones por minuto por dirección. Al pasarse responde 429 |
| Sesión | Cookie `HttpOnly`, `Secure` y `SameSite=Lax`, que vence a los 7 días sin uso |
| CSRF | Toda petición que cambia algo comprueba que viene de la propia web |
| CORS | Cerrado: ningún otro sitio puede leer las respuestas |
