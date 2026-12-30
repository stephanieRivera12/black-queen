# Cómo se decide

La forma de los archivos está en `ejemplo/decisiones.md` y `ejemplo/adr/`.

## Qué entra al mapa

Repasa estos temas: tipo de aplicación y organización del código, lenguaje, persistencia, autenticación, integraciones, comunicación, procesos en segundo plano, caché, archivos, despliegue, observabilidad y pruebas.

Un tema entra solo si un requisito, una restricción o una pantalla lo necesita, y `Por qué hace falta` dice cuál, con su ID. Los demás no se mencionan. Ordena las filas para que cada decisión vaya después de las que la condicionan.

## Qué se recomienda

Usa `catalogo/indice.md` para pasar de las señales del producto a las opciones. "Por si crece" no es una señal: va en `Cómo crece` del RFC.

Un precio, un límite o una versión se consulta en la fuente oficial en ese momento y se escribe con enlace y fecha. Sin fuente, di que no lo sabes. El arquitecto no consulta la web: el costo mensual de lo elegido, al inicio y al crecer, y sus límites fijos quedan en su `Resultado`, después del `ADR-NNN` si lo tiene, y de ahí salen los `Costos` del RFC.

## Un servicio de AWS

El producto se construye y se prueba en el computador, sin una cuenta. Por eso, antes de recomendar un servicio de AWS revisa si AWS Emulator, su emulador oficial, lo soporta:

1. Anota qué operaciones usará el producto, no solo el nombre del servicio.
2. Búscalas en el [registro de pruebas](https://github.com/aws/aws-emulator-evaluation-suite) y mira el puntaje del servicio en las [versiones publicadas](https://github.com/aws/aws-emulator/releases). El procedimiento está en la [guía oficial](https://docs.aws.amazon.com/emulator/latest/userguide/check-project.html).
3. Escribe el resultado junto a la decisión, con enlace y fecha: `AWS Emulator: soportado`, `soportado en parte: <qué falta>` o `no soportado`. Que una prueba aparezca no basta: AWS publica también las pruebas que el emulador todavía no pasa. El puntaje es por servicio ("40 de 50"), no por operación. Es `soportado` solo si pasan las de esas operaciones. Si no lo sabes, `soportado en parte` o `sin confirmar`, nunca un sí.

Si algo falta, díselo a la usuaria entre lo que se pierde: esa parte solo se prueba en una cuenta, que puede costar. Soportado no quiere decir igual: el emulador no comprueba permisos ni sirve para medir carga, y eso se prueba en AWS.

## El mensaje

Una decisión por mensaje, para alguien que no tiene que conocer la tecnología: cada nombre técnico va con lo que hace.

```
**¿<qué se decide>?**
Importa porque <qué cambia en este producto>.

1. **<opción>**: ganas <…>, pierdes <…>.
2. **<opción>**: ganas <…>, pierdes <…>.

Recomiendo la <n> porque <señal de este producto>. Elegiría otra si <qué tendría que cambiar>.
```

Son 2 o 3 opciones que de verdad elegirías en algún caso. Si solo hay una sensata, dilo y pide confirmación.

## Dónde queda

Escríbelo al recibir la respuesta. El arquitecto no ve la conversación: lo que no quede en un archivo se pierde.

| La decisión | Dónde |
|---|---|
| Revertirla sale caro o afecta a varias funcionalidades | Un ADR, y su `ADR-NNN` en `Resultado` |
| Cualquier otra | En `Resultado`, en una línea: qué se eligió y por qué, qué se descartó y por qué |
| El tema resultó innecesario | Estado `descartada`, y la razón en `Resultado` |

El ADR nace `aceptado`, porque se escribe con el sí de la usuaria. `Opciones` recoge las que se mostraron y `Qué cambia para el producto` habla de uso, costo o plazo, sin tecnología.

Un ADR aceptado no se reescribe. Si la decisión cambia, uno nuevo lleva `reemplaza: ADR-NNN`; el anterior pasa a `reemplazado` con `reemplazado_por`, y la fila del mapa apunta al nuevo.

## Prueba corta

Cuando ninguna fuente resuelve la duda y equivocarse sale caro, propón probarlo. El ADR queda `en-prueba`, su fila del mapa sigue `pendiente` y su `Decisión` dice la pregunta, la medida de éxito con número y el tiempo máximo. Se hace solo con el sí de la usuaria y su código se desecha. Con el resultado, el ADR se completa y pasa a `aceptado`, y su fila a `decidida`.
