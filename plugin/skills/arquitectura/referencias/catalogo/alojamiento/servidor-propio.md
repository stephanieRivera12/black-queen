---
nombre: Servidor propio
grupo: alojamiento
revisado: 2026-12-23
---

## En una frase
Una máquina propia o alquilada donde se instala y se cuida todo, por ejemplo con Docker Compose y un proxy.

## Conviene cuando
- Alguien sabe operarlo y tiene tiempo para hacerlo.
- El presupuesto mensual debe ser fijo, o los datos deben quedar en equipos propios.
- Un producto interno o pequeño que cabe en una máquina.

## No conviene cuando
- Nadie puede atender una caída, un disco lleno o una actualización de seguridad.
- El producto no puede detenerse y solo hay una máquina.
- Hay picos grandes y poco frecuentes.

## Qué cuesta
- Te ata: poco al proveedor; te ata a quien sabe cómo está montado.
- Cómo se sale: se llevan contenedores, configuración y copias de la base a otra máquina.
- Actualizaciones, cortafuegos, certificados, copias y alertas son trabajo propio; Caddy automatiza los certificados.

## Hasta dónde escala y qué se cambia después
- Aviso: la máquina se llena o va justa. Siguiente paso: una mayor, o sacar la base a otra.
- Aviso: una caída cuesta demasiado. Siguiente paso: pasar a una plataforma administrada.

## Combina con
- `despliegue/monolito-modular.md`.
- `persistencia/sqlite.md` o `persistencia/postgresql.md`.

## Errores comunes
- Copias de seguridad en la misma máquina, o que nunca se restauran.
- Dejar la base abierta a internet.
- No automatizar las actualizaciones de seguridad.

## Fuentes
- Ubuntu Server, Security suggestions: https://ubuntu.com/server/docs/explanation/security/security_suggestions/ (consultado el 2026-12-23)
- Docker, Docker Compose: https://docs.docker.com/compose/ (consultado el 2026-12-23)
- Caddy, Automatic HTTPS: https://caddyserver.com/docs/automatic-https (consultado el 2026-12-23)
- PostgreSQL, Backup and Restore: https://www.postgresql.org/docs/current/backup.html (consultado el 2026-12-23)
