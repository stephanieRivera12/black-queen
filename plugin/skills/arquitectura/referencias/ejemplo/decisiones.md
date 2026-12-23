# Mapa de decisiones

Van en orden de dependencia: cada una condiciona a las siguientes.

| ID | Tema | Por qué hace falta | Estado | Decidió | Resultado |
|---|---|---|---|---|---|
| D-001 | Organización del código | Los envíos salen en su fecha aunque nadie use la web (FR-003) | decidida | Ana Torres | ADR-001 |
| D-002 | Base de datos | Cada negocio ve solo lo suyo y los datos se borran en 30 días (NFR-001, NFR-003) | decidida | Ana Torres | ADR-002 |
| D-003 | Lenguaje y framework | La web y el proceso de envío comparten las reglas (ADR-001) | decidida | Claude (delegado) | TypeScript para la web y para el proceso de envío |
| D-004 | Inicio de sesión | Hay que saber qué negocio pide los datos (NFR-003) | decidida | Ana Torres | Correo y contraseña, una cuenta por negocio |
| D-005 | Conexión con WhatsApp | Los mensajes van por el canal oficial de empresas (RES-001) | decidida | Ana Torres | API oficial de WhatsApp para empresas, sin intermediario |
| D-006 | Cola de envíos | Cada recordatorio sale en su fecha (FR-003) y un envío fallido se reintenta una vez (alcance del PRD, sección 5) | decidida | Claude (delegado) | La tabla de recordatorios de PostgreSQL, sin sistema aparte |
| D-007 | Guardar mensajes en caché | El estado de los envíos debe verse al día (FR-007) | descartada | Ana Torres | Con pocos negocios, la base de datos responde sola |
| D-008 | Alojamiento | Enviar el 99 % de los recordatorios en su día sin nadie que cuide servidores (NFR-002) | decidida | Ana Torres | Plataforma administrada: la web y el proceso de envío como dos procesos, con PostgreSQL administrado |
