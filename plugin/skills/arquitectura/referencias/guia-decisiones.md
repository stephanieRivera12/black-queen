# Cómo se decide

La forma de los archivos está en `ejemplo/decisiones.md` y `ejemplo/adr/`.

## Qué entra al mapa

Repasa estos temas: tipo de aplicación y organización del código, lenguaje, persistencia, autenticación, integraciones, comunicación, procesos en segundo plano, caché, archivos, despliegue, observabilidad y pruebas.

Un tema entra solo si un requisito, una restricción o una pantalla lo necesita, y `Por qué hace falta` dice cuál, con su ID. Los demás no se mencionan. Ordena las filas para que cada decisión vaya después de las que la condicionan.

## Qué se recomienda

Usa `catalogo/indice.md` para pasar de las señales del producto a las opciones. "Por si crece" no es una señal: va en `Cómo crece` del RFC.

Un precio, un límite o una versión se consulta en la fuente oficial en ese momento y se escribe con enlace y fecha. Sin fuente, di que no lo sabes.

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
