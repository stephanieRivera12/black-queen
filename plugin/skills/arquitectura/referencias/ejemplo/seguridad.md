# Seguridad

Reglas generales. Lo propio de cada funcionalidad va en su ficha.

- Todo pasa por HTTPS.
- La contraseña se guarda como huella lenta con sal. Los intentos de inicio de sesión se limitan.
- La sesión usa una cookie que el navegador no envía desde otros sitios.
- El servidor comprueba en cada petición que el dato es del negocio que inició sesión.
- Toda entrada se valida en el servidor.
- Los avisos que llegan de WhatsApp se aceptan solo con una firma válida.
- Las claves de WhatsApp y de la base van en variables de entorno, nunca en el código.
- Los registros no llevan nombres, teléfonos ni montos.
