# Contratos

Convenciones de todo el sistema. Cada endpoint se describe en su ficha.

- Las peticiones y respuestas van en JSON.
- Las fechas se escriben como AAAA-MM-DD y los montos como texto con dos decimales.
- Un error responde con `{"error": {"codigo": "fecha_pasada", "mensaje": "Elige una fecha futura"}}`. El mensaje está en español y no revela datos internos.
- Sin sesión se responde 401. Un dato de otro negocio responde 404, como si no existiera.
- La web y sus endpoints se publican juntos, así que no se versionan. Los avisos de WhatsApp siguen el formato de su API oficial.
- Un aviso repetido de WhatsApp no cambia nada la segunda vez.
