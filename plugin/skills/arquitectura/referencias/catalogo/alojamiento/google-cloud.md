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
- El programa necesita que su disco permanezca: el del contenedor no se conserva.
- Se quiere solo publicar una web sin gestionar proyecto, permisos ni imagen.

## Qué cuesta
- Te ata: permisos, disparadores y servicios del proveedor que se usen alrededor.
- Cómo se sale: la imagen de contenedor corre en otras plataformas; se reemplazan los servicios de alrededor.

## Hasta dónde escala y qué se cambia después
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
