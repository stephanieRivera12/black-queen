---
nombre: Google Cloud (Cloud Run)
grupo: alojamiento
revisado: 2026-12-23
---

## En una frase
Cloud Run ejecuta contenedores sin administrar servidores, como servicios web, trabajos que terminan o trabajadores.

## Conviene cuando
- Un trabajo que corre, termina y se apaga: procesamiento programado de archivos.
- Una API en contenedor, en cualquier lenguaje, con tráfico irregular.
- El equipo o la organización ya usan Google Cloud.

## No conviene cuando
- El programa necesita un disco como el de una máquina: el del contenedor no se conserva, y un volumen de Cloud Storage no bloquea archivos.
- Se quiere publicar una web sin gestionar un proyecto de nube ni sus permisos.

## Qué cuesta
- Te ata: permisos, disparadores y servicios del proveedor que se usen alrededor.
- Cómo se sale: la imagen de contenedor corre en otras plataformas; se reemplazan los servicios de alrededor.

## Hasta dónde escala y qué se cambia después
- Se puede publicar desde el código: la imagen se construye sola.
- Un servicio suma copias según los pedidos y puede bajar a cero.
- Aviso: la primera respuesta tras un rato tarda. Siguiente paso: dejar una copia mínima encendida.
- Aviso: tantas copias ahogan la base. Siguiente paso: poner un máximo.

## Combina con
- `lenguaje/fastapi.md` y `lenguaje/go.md`.
- `despliegue/serverless.md`.

## Errores comunes
- Escribir archivos en el disco del contenedor, que ocupa memoria y se pierde.
- No atender la señal de apagado.
- No escuchar en el puerto que indica la plataforma.

## Fuentes
- Google Cloud, What is Cloud Run: https://docs.cloud.google.com/run/docs/overview/what-is-cloud-run (consultado el 2026-12-23)
- Google Cloud, Container runtime contract: https://docs.cloud.google.com/run/docs/container-contract (consultado el 2026-12-23)
- Google Cloud, Deploy from source: https://docs.cloud.google.com/run/docs/deploying-source-code (consultado el 2026-12-23)
- Google Cloud, Cloud Storage volume mounts: https://docs.cloud.google.com/run/docs/configuring/services/cloud-storage-volume-mounts (consultado el 2026-12-23)
