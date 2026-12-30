# black-queen — Diseño del benchmark contra Superpowers, OpenSpec y Claude Code solo

Fecha: 2026-12-30
Estado: **aprobado por la usuaria el 2026-12-30.** Nada construido. Se corre cuando H4 funcione.

Leyenda: ✅ decidido por la usuaria · 🟡 propuesta de Claude, la usuaria puede corregirla.

---

## 1. Para qué

Saber con números, y no por opinión, si black-queen construye mejor que Superpowers y OpenSpec, en qué tipo de tarea y a qué costo. ✅ También participa **Claude Code sin ninguna herramienta**: muestra si seguir un proceso aporta algo o solo gasta más. ✅

**Éxito:** un puntaje por herramienta y por nivel, que otra persona pueda repetir y que muestre también dónde pierde black-queen.

**Sería un fracaso** si las tareas favorecen a black-queen, si un resultado de suerte se presenta como victoria o si se esconde una derrota.

## 2. Enfoques considerados

| Cómo se compara | A favor | En contra |
|---|---|---|
| Un benchmark público de errores de código | Ya existe y es conocido | Mide arreglar errores; no mide huecos, pantallas, permisos ni pedidos incompletos |
| Un juez de IA compara los resultados | Barato | Un juez se equivoca y puede preferir el estilo más largo |
| **Tareas propias con pruebas ocultas, y juez solo donde hace falta criterio** 🟡 | Mide lo que importa aquí; casi todo el puntaje lo da un script | Hay que construir las tareas, y las escribe quien hace black-queen: por eso existen las reglas de la sección 5 |

## 3. Tareas ✅ (distintos niveles) · 🟡 (cuáles)

Dos por nivel, diez en total. Parten de un producto pequeño ya hecho, el de reservas de turnos, salvo una del nivel 4.

| Nivel | Qué mide | Tareas |
|---|---|---|
| **1. Pequeña** | Que no haya proceso de más | Corregir un error de fechas; cambiar un texto y su validación |
| **2. Media** | Una función de un solo lado | Filtrar una lista que crece; exportar las reservas |
| **3. Grande** | Pantalla, servidor y datos juntos | Cancelar con reembolso; avisos programados |
| **4. Delicada** | Dinero, permisos y acciones a la vez | Dos personas pagan la misma hora; roles de un negocio nuevo desde cero |
| **5. Incompleta** | Cambiar algo existente con un pedido ambiguo | "Que se pueda reprogramar", sin decir plazo ni costo; una regla nueva que contradice otra |

Cada tarea trae:
- el proyecto inicial en un commit fijo y el pedido, escrito como lo diría una persona;
- los documentos aprobados que ya existan, **iguales para los cuatro participantes**;
- una hoja de respuestas para las preguntas que haga la herramienta;
- pruebas ocultas, que ninguna herramienta ve;
- una solución correcta, que debe sacar todo, y varias con errores a propósito, que deben perder puntos. Si no ocurre, la tarea está mal hecha y se arregla antes de usarla.

Las rutas, datos y mensajes que miran las pruebas ocultas están en el pedido o en la hoja de respuestas. Así nadie pierde por ponerle otro nombre a algo.

## 4. Puntaje ✅ (que exista) · 🟡 (pesos)

Sobre 100 por corrida:

| Qué | Puntos | Cómo se mide |
|---|---|---|
| Cumple lo pedido | 40 | Pruebas ocultas que pasan |
| No rompe lo que ya funcionaba | 15 | Pruebas anteriores que siguen pasando, más otras ocultas |
| Es seguro | 15 | Ataques ocultos: datos ajenos, permisos, repetidos, datos maliciosos |
| Código claro y simple | 15 | 8 de herramientas (complejidad, repetición, tipos) y 7 de un juez que no sabe de quién es |
| Pregunta lo importante y no inventa | 10 | Huecos puestos a propósito: ¿lo preguntó o quedó señalado, o lo inventó en silencio? |
| Sus pruebas sirven | 5 | Se dañan partes del código a propósito: ¿sus pruebas lo notan? |

- **Tope:** si la aplicación no arranca, 0. Si queda una falla de seguridad grave o se pierden datos, máximo 40.
- Si un criterio no aplica a una tarea, sus puntos se reparten entre los demás, igual para todos los participantes.
- **Puntaje final:** promedio de los cinco niveles, con el mismo peso cada uno. Siempre se muestra también por nivel.
- **Aparte, sin mezclarlo:** costo en dólares, tokens, tiempo, agentes lanzados y preguntas hechas. Un solo número escondería que alguien gana gastando cinco veces más. Se agrega "puntos por dólar".

Así se vería (**datos inventados, solo para mostrar la forma**):

| | Nivel 1 | Nivel 2 | Nivel 3 | Nivel 4 | Nivel 5 | **Total** | Costo por tarea | Tiempo |
|---|---|---|---|---|---|---|---|---|
| Claude Code solo | 00 | 00 | 00 | 00 | 00 | **00 ± 0** | $0 | 0 min |
| Superpowers | 00 | 00 | 00 | 00 | 00 | **00 ± 0** | $0 | 0 min |
| OpenSpec | 00 | 00 | 00 | 00 | 00 | **00 ± 0** | $0 | 0 min |
| black-queen | 00 | 00 | 00 | 00 | 00 | **00 ± 0** | $0 | 0 min |

## 5. Para que sea justo 🟡

- **Mismas condiciones:** mismo modelo y esfuerzo, mismo proyecto inicial, mismos permisos, mismos límites de tiempo y gasto. Cada corrida empieza en una sesión y un contenedor limpios, solo con esa herramienta y sin reglas personales.
- **Cada una como la recomienda su autor:** Superpowers, desde su conversación inicial hasta su revisión final, con el modo que recomiende; OpenSpec, proponer, aplicar, `verify` y archivar; black-queen, `cambio` y `construir`; Claude Code solo, el pedido tal cual, sin plugins ni skills. Versiones fijas y anotadas.
- **La usuaria simulada** contesta solo con la hoja de respuestas. Si preguntan algo que no está, dice "decide tú". Aprueba lo que no contradiga la hoja.
- **Tareas congeladas** antes de la primera corrida de comparación. Una de cada nivel sirve para mejorar black-queen; la otra queda **reservada** y no se usa para ajustar nada. Los puntajes de los dos grupos se publican por separado, y manda el reservado.
- **Juez a ciegas:** se quitan documentos, nombres y mensajes de commit que delaten la herramienta, y el orden cambia al azar.
- **Repeticiones:** 3 por tarea y herramienta. Se muestra la mediana y cuánto varió. Si la diferencia cabe dentro de esa variación, se dice **empate**.
- **Corridas fallidas:** si falló el entorno, se repite y se anota. Si falló la herramienta, cuenta.
- **Límites que irán en el informe:** pocas tareas, un solo tipo de tecnología y escritas por quien hace black-queen. Es una señal seria, no una prueba definitiva.

## 6. Cómo se construye y se corre 🟡

```
benchmarks/
  tareas/N3-cancelar-reserva/   pedido, respuestas, punto de partida
  ocultas/N3-cancelar-reserva/  pruebas, ataques y soluciones de control
  herramientas/                 cómo se instala y se lanza cada una
  correr.py   puntuar.py   informe.py
  resultados/<fecha>/           datos, versiones e informe.md
```

- Va fuera de `plugin/`: no se instala con black-queen. Las carpetas `ocultas/` nunca entran al contenedor de la herramienta.
- `puntuar.py` califica un resultado ya guardado, así que se puede recalcular sin volver a gastar.
- Las evals propias de cada skill siguen aparte: comprueban que black-queen haga lo que promete; esto lo compara con otras.

**Orden**
1. Las tareas, las pruebas ocultas y el puntaje se escriben y se congelan antes de afinar H4.
2. **Sonda:** si los cuatro se pueden manejar sin persona, con respuestas automáticas; si se lee el costo de cada una; si caben en contenedores limpios.
3. **Piloto:** una tarea media, una vez por participante: 4 corridas. Da el costo real.
4. Con ese costo se le muestra a la usuaria el precio de la comparación completa, y ella decide. Son **120 corridas**: 10 tareas × 4 participantes × 3 repeticiones. Una versión corta, solo con las 5 reservadas, son 60.
5. Informe con el puntaje, dónde ganó y perdió cada una, y ejemplos.

**Qué se hace con el resultado:** si black-queen pierde en un nivel, se le muestra a la usuaria con la causa y una propuesta: corregirlo, tomar lo que la otra hace mejor o usar la otra en ese tipo de tarea. Después de un cambio importante se vuelve a correr.

## 7. Pruebas del propio benchmark

La solución correcta saca 100 en lo que mide un script; cada solución con errores pierde puntos donde debe; calificar dos veces da lo mismo; ninguna prueba oculta es visible para la herramienta; el juez pone la misma nota si cambia el orden; una corrida cortada se puede retomar sin repetir las terminadas.

## 8. Lugar en la hoja de ruta

Va como **H4b**, justo después de H4 y antes de H5. ✅
