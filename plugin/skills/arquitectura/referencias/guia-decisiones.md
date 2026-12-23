# Cómo se decide

Para el mapa de decisiones y para cada decisión con la usuaria. La forma de los archivos está en `ejemplo/decisiones.md` y `ejemplo/adr/`.

## Qué entra al mapa

Repasa estos temas, en este orden: tipo de aplicación y organización del código, lenguaje, persistencia, autenticación, integraciones, comunicación, procesos en segundo plano, caché, archivos, despliegue, observabilidad y pruebas.

Un tema entra solo si un requisito, una restricción o una pantalla lo necesita, y `Por qué hace falta` dice cuál, con su ID. Los demás no se mencionan. Ordena las filas para que cada decisión vaya después de las que la condicionan.

## Qué se recomienda

Usa `catalogo/indice.md` para pasar de las señales del producto a las opciones. Parte de la base simple y suma una pieza solo cuando una señal concreta la pide, y solo en la parte del producto que la pide. "Por si crece" no es una señal: va en `Cómo crece` del RFC.

Pregunta una señal solo si falta en los documentos y su respuesta cambiaría la recomendación.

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

En el ADR, `Opciones` recoge las que se mostraron y `Qué cambia para el producto` habla de uso, costo o plazo, sin tecnología.

Un ADR aceptado no se reescribe. Si la decisión cambia, uno nuevo lleva `reemplaza: ADR-NNN`; el anterior pasa a `reemplazado` con `reemplazado_por`.

## Prueba corta

Cuando ninguna fuente resuelve la duda y equivocarse sale caro, propón probarlo. El ADR queda `en-prueba` y su `Decisión` dice la pregunta, la medida de éxito con número y el tiempo máximo. Se hace solo con el sí de la usuaria y su código se desecha. Con el resultado, el ADR se completa y pasa a `aceptado`.
