# Mapa de decisiones

Van en orden de dependencia: cada una condiciona a las siguientes.

| ID | Tema | Por qué hace falta | Estado | Decidió | Resultado |
|---|---|---|---|---|---|
| D-001 | Organización del código | Los envíos salen en su fecha aunque nadie use la web (FR-003) | decidida | Ana Torres | ADR-001 |
| D-002 | Base de datos | Cada negocio ve solo lo suyo y los datos se borran en 30 días (NFR-001, NFR-003) | decidida | Ana Torres | ADR-002 |
| D-003 | Lenguaje y framework | La web y el proceso de envío comparten las reglas (ADR-001) | decidida | Claude (delegado) | TypeScript, porque la web y el envío comparten las reglas. Se descartó un lenguaje distinto para cada proceso: las reglas se escribirían dos veces. |
| D-004 | Inicio de sesión | Hay que saber qué negocio pide los datos (NFR-003) | decidida | Ana Torres | Correo y contraseña, una cuenta por negocio, para saber quién pide los datos. Se descartaron varias cuentas por negocio: ningún requisito pide repartir permisos. |
| D-005 | Conexión con WhatsApp | Los mensajes van por el canal oficial de empresas (RES-001) | decidida | Ana Torres | API oficial para empresas, porque el producto exige ese canal. Cobra por mensaje entregado, según el país de cada cliente: falta confirmar cuánto ([precios](https://developers.facebook.com/docs/whatsapp/pricing), 2026-12-29). Una cuenta nueva escribe a 250 personas distintas en 24 horas, y a 2.000 con el negocio verificado ([límites](https://developers.facebook.com/docs/whatsapp/messaging-limits), 2026-12-29). Se descartó un intermediario: es otra pieza que pagar y otro que ve los teléfonos. |
| D-006 | Cola de envíos | Cada recordatorio sale en su fecha (FR-003) y un envío fallido se reintenta una vez (alcance del PRD, sección 5) | decidida | Claude (delegado) | La tabla de recordatorios, que no suma otra pieza. Se descartó un sistema de colas aparte: con pocos negocios no hace falta. |
| D-007 | Guardar mensajes en caché | El estado de los envíos debe verse al día (FR-007) | descartada | Ana Torres | Con pocos negocios, la base de datos responde sola |
| D-008 | Alojamiento | Enviar el 99 % de los recordatorios en su día sin nadie que cuide servidores (NFR-002) | decidida | Ana Torres | Render, una plataforma administrada, con dos procesos y PostgreSQL administrado, para que nadie cuide servidores. Al mes, la web cuesta 7 USD al inicio y 25 USD al crecer; el envío, 7 USD; la base, 6 USD y 19 USD, más 0,30 USD por cada GB guardado ([precios](https://render.com/pricing), 2026-12-29). La base puede volver a cualquier momento de los últimos 3 días, salvo los últimos 10 minutos ([copias](https://render.com/docs/postgresql-backups), 2026-12-29). Se descartó un servidor propio: alguien tendría que mantenerlo. |
