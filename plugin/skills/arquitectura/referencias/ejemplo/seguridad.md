# Seguridad

Reglas generales. Lo propio de cada funcionalidad va en su ficha.

## Riesgos

Son las dos listas de OWASP: `A`, de la web (2025), y `API`, de los servicios (2023).

| Riesgo | ¿Aplica? | Por qué | Control |
|---|---|---|---|
| A01, API1, API3: ver o cambiar lo de otro | Sí | Varios negocios comparten la misma base | El servidor busca cada dato dentro del negocio de la sesión, y solo acepta y devuelve los campos del contrato |
| A02, API8: configuración descuidada | Sí | La web es pública | Todo pasa por HTTPS. Las respuestas llevan cabeceras que impiden cargar código ajeno o abrir la web dentro de otra. Las claves van en variables de entorno, nunca en el código |
| A03: piezas de terceros con fallos | Sí | Usa paquetes de otros | Versiones fijas y revisión automática en cada cambio |
| A04: datos sin cifrar | Sí | Guarda contraseñas, teléfonos y deudas | La contraseña se guarda como huella lenta con sal. La base y sus copias van cifradas |
| A05: inyección | Sí | La persona escribe nombres y montos | Toda entrada se valida en el servidor, las consultas usan parámetros y lo escrito se muestra como texto |
| A06, API6: abusar de una función | Sí | Alguien podría acosar con mensajes | Hay que confirmar que el cliente aceptó, la baja corta todo y se vigila cuántos la piden |
| A07, API2: entrar como otra persona | Sí | Hay cuentas con contraseña | Límite de intentos y sesión, abajo. Un ingreso fallido no revela si la cuenta existe |
| A08, API10: confiar en lo que llega de fuera | Sí | WhatsApp manda avisos | Se aceptan solo con una firma válida y sus campos se validan como cualquier entrada |
| A09: no enterarse de un ataque | Sí | Nadie vigila la web a mano | Se registran los ingresos fallidos y los límites superados, sin nombres, teléfonos ni montos, y se avisa si se disparan |
| A10: errores mal manejados | Sí | La base o WhatsApp pueden fallar | Un cambio se guarda entero o no se guarda, y el mensaje no revela datos internos |
| API4: gastar sin límite | Sí | Cada mensaje de WhatsApp cuesta | Límite de ráfagas, abajo, y listas con tamaño máximo |
| API5: usar funciones de otro rol | No | Hay un solo tipo de cuenta y ninguna función de administración | — |
| API7: hacer que el servidor abra una dirección ajena | No | Solo llama a WhatsApp, nunca a una dirección que alguien escriba | — |
| API9: versiones olvidadas | No | La web y sus endpoints se publican juntos: hay una sola versión | — |

## Controles

| Tema | Regla |
|---|---|
| Intentos y ráfagas | 10 ingresos fallidos en 15 minutos por cuenta y 120 peticiones por minuto por negocio. Al pasarse responde 429 con `Retry-After`. La cuenta se lleva en PostgreSQL, para que valga con varias copias |
| Sesión | Cookie `HttpOnly`, `Secure` y `SameSite=Lax`. Cambia al entrar, vence a los 7 días sin uso y deja de servir al salir |
| CSRF | Además de `SameSite`, toda petición que cambia algo comprueba que viene de la propia web |
| CORS | Cerrado: ningún otro sitio puede leer las respuestas |
