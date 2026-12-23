---
nombre: Serverless (funciones)
grupo: despliegue
revisado: 2026-12-22
---

## En una frase
El código se publica como funciones que el proveedor enciende cuando llega un pedido y multiplica solo.

## Conviene cuando
- El uso es ocasional o a ráfagas: un formulario que se llena pocas veces al día, un pico al abrir inscripciones.
- Nadie puede encargarse de mantener servidores.
- Hay que reaccionar a sucesos: se sube un archivo, llega un mensaje.

## No conviene cuando
- Un proceso largo que no se puede partir: cada ejecución tiene un tiempo máximo.
- La demora del primer arranque es inaceptable en una respuesta a una persona.
- El tráfico es parejo y mantiene ocupado un servidor: puede salir más caro.
- El programa necesita guardar estado en memoria entre pedidos.

## Qué cuesta
- Dependencia del proveedor: cambiar puede exigir tocar código y herramientas.
- Probar la integración y depurar es más difícil.
- El estado va fuera de la función, y es más lento que la memoria.

## Hasta dónde escala y qué se cambia después
- El proveedor crea más copias solo, hasta un límite de ejecuciones simultáneas.
- Aviso: la base de datos u otro servicio no aguanta tantas copias. Siguiente paso: limitar cuántas copias pueden correr a la vez.
- Aviso: uso constante o trabajos que rozan el tiempo máximo. Siguiente paso: mover esa parte a un proceso siempre encendido.

## Combina con
- `comunicacion/eventos-y-colas.md`: la cola dispara la función.
- `codigo/hexagonal.md`: las reglas quedan separadas del formato del proveedor.

## Errores comunes
- No prever que un mismo suceso llegue dos veces.
- Una función que se vuelve a disparar a sí misma.
- Abrir la conexión a la base en cada ejecución en vez de reutilizarla.
- Guardar datos de una persona en el entorno que se reutiliza.

## Fuentes
- Mike Roberts, Serverless Architectures (martinfowler.com): https://martinfowler.com/articles/serverless.html (consultado el 2026-12-22)
- AWS, Lambda best practices: https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html (consultado el 2026-12-22)
