---
nombre: AWS
grupo: alojamiento
revisado: 2026-12-28
---

## En una frase
Nube amplia: funciones (Lambda), contenedores (ECS con Fargate), servidores (EC2), trabajos por lotes y bases.

## Conviene cuando
- El equipo o la organización ya usan AWS.
- Trabajo por sucesos: llega un archivo o un mensaje y se procesa.
- Se necesita controlar región, redes y permisos con detalle, o piezas que una plataforma simple no tiene.

## No conviene cuando
- Una o dos personas sin experiencia en AWS con una web corriente: la configuración pesa más que el producto.
- Se busca publicar sin aprender permisos ni redes.

## Qué cuesta
- Te ata: disparadores, permisos y servicios propios como DynamoDB o las colas.
- Cómo se sale: los contenedores y las bases relacionales se mudan; lo atado a sus servicios se reescribe.
- La seguridad se reparte: AWS cuida la infraestructura y tú la configuración, los datos y, en EC2, el sistema.

## Hasta dónde escala y qué se cambia después
- Hay un servicio para casi cada paso siguiente.
- Aviso: un trabajo supera lo que aguanta una función. Siguiente paso: un contenedor o un trabajo por lotes.

## Combina con
- `despliegue/serverless.md`.
- `persistencia/dynamodb.md` o una base relacional administrada.

## Errores comunes
- Dar permisos amplios para que funcione.
- No poner alertas de gasto ni de errores.
- Elegir un servicio sin revisar antes si AWS Emulator lo soporta: no se podría probar en el computador. Los pasos están en `guia-decisiones.md`.
- Elegir muchos servicios para un producto pequeño.

## Fuentes
- AWS, What is AWS Lambda?: https://docs.aws.amazon.com/lambda/latest/dg/welcome.html (consultado el 2026-12-23)
- AWS, Overview of AWS, Compute services: https://docs.aws.amazon.com/whitepapers/latest/aws-overview/compute-services.html (consultado el 2026-12-23)
- AWS, Shared Responsibility Model: https://aws.amazon.com/compliance/shared-responsibility-model/ (consultado el 2026-12-23)
- AWS, What is AWS Emulator?: https://docs.aws.amazon.com/emulator/latest/userguide/what-is-service.html (consultado el 2026-12-28)
- AWS, Emulator fidelity: https://docs.aws.amazon.com/emulator/latest/userguide/fidelity.html (consultado el 2026-12-28)
