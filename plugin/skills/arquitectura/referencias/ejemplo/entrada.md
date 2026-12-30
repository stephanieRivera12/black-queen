---
tipo: prd
fuente: docs/prd/taller/prd.md
version_prd: 1
ux: docs/ux/taller
proyecto: nuevo
fecha: 2026-12-22
---

## Respuestas

- ¿Cuánto se puede gastar al mes? "Hasta 60 dólares. Los mensajes de WhatsApp van aparte".
- Si se daña todo, ¿cuánto puede estar caído y cuántos datos se pueden perder? "Que vuelva en 8 horas como mucho, y perder solo la última hora".
- ¿Quién recibe el aviso cuando algo falla? "Yo, por correo, porque soy quien lo mantiene".
- ¿Qué hacemos si WhatsApp no responde y no sabemos si el mensaje salió? "Que no lo mande otra vez, prefiero llamar. Si después confirma que salió, que quede como enviado".
- Si WhatsApp avisa más tarde que un mensaje no llegó, ¿también se reintenta? "Sí, una vez, igual que los otros. Pero no si ya pagó".
- Si el envío estuvo detenido y vuelve, ¿qué pasa con lo atrasado? "Que mande lo pendiente. Lo que ya venció, que salga como que no llegó. Y que avise a quien mantiene el producto".
- Si se marca un pago por error, ¿se puede deshacer? "En la primera versión, no".
- Si se borra a un cliente con un mensaje saliendo, ¿qué pasa con ese mensaje? "Que se borre todo ya. Si ese último le llega, no importa".
- ¿Apruebas la arquitectura completa? "Sí, la apruebo".

## Funcionalidades

| F | Título | Cubre | Pantallas |
|---|---|---|---|
| F-001 | Programar un recordatorio | US-001, FR-001, FR-002, FR-006 | inicio.html |
| F-002 | Enviar el recordatorio y avisar si falla | US-002, FR-003, FR-004 | aviso.html, inicio.html |
| F-003 | Dejar de recibir mensajes | US-003, FR-005, FR-006 | aviso.html, inicio.html |
| F-004 | Ver el estado de los recordatorios | US-004, FR-007 | inicio.html |
| F-005 | Registrar que un cliente pagó | US-005, FR-008 | inicio.html |
