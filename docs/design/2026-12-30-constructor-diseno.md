# black-queen — Diseño del constructor (H4)

Fecha: 2026-12-30
Estado: **aprobado por la usuaria el 2026-12-30.** Nada construido. Va después de H3.
Reemplaza, junto con `2026-12-30-contrato-diseno.md` (H3), al diseño conjunto `2026-12-25-construccion-diseno.md`. La numeración se conserva: las secciones 1 a 5 citadas aquí, incluidas las cuatro puertas (3.1), están en H3.

Leyenda: ✅ decidido por la usuaria · 🟡 propuesta de Claude, la usuaria puede corregirla.

**Qué cambia frente al diseño del 25 de diciembre**
- Cada tarea tiene su propia revisión, no solo las delicadas (6.3). ✅
- Hay dos modos: con agentes y en línea (6.3). ✅
- La comparación con Superpowers pasa a un benchmark con puntaje que incluye OpenSpec (16). ✅

---

## Para qué

Toma una historia aprobada, la programa, la prueba, la revisa y guarda su avance, sin que la usuaria esté presente y con un gasto medido.

**Éxito:** la usuaria aprueba la primera versión mínima y después solo responde dudas. Puede cerrar el computador a mitad de una historia y seguir otro día. Sabe siempre qué está hecho, qué falta y qué se decidió sin ella.

**No-objetivos (esta versión)**
- Varias historias a la vez (H6), tablero y reportes de 8:00 y 18:00 (H7), despliegue a producción, pruebas de ataque activas, carga con k6, restaurar un respaldo y volver a la versión anterior (H8). SonarQube y el escaneo básico con ZAP se adelantan a H4. ✅
- Convertir aprendizajes en reglas o linters de forma automática (H9). H4 los guarda y los busca. 🟡
- Revisores separados de rendimiento, arquitectura y alcance: son de H5. H4 trae el lector del plan, el revisor de cada tarea, el verificador y el de seguridad para riesgo alto. 🟡

**Anti-objetivos (sería un fracaso aunque funcione)**
- El agente inventa un comportamiento y nadie se entera.
- Un % de avance que es la opinión del agente.
- Perder o rehacer trabajo al cortar la sesión.
- Cargar toda la memoria o todos los documentos en cada historia.
- Pruebas en verde porque se debilitaron.
- Una regla aprobada que nadie construyó, o algo construido que nadie pidió, sin que se note.
- Llenar el computador de la usuaria con bases de datos, lenguajes o paquetes de cada proyecto. ✅
- Un producto que funciona en local y falla al desplegarse. ✅

## Enfoques considerados

| Cómo se construye | A favor | En contra |
|---|---|---|
| Un agente por historia y otro que la revisa | Pocos agentes | En una historia grande se llena el contexto y un error temprano se nota al final |
| Agentes según tamaño y riesgo; revisión solo en tareas delicadas | Más barato. Fue la elección del 25 de diciembre | Una tarea normal mal hecha se descubre al cerrar la historia |
| **Un agente y una revisión por tarea; en línea para lo pequeño, también con revisión** ✅ (2026-12-30) | Cada error se corrige antes de construir encima | Cerca del doble de agentes (14) |

| Memoria | A favor | En contra |
|---|---|---|
| **A. Archivos del proyecto y buscador propio** ✅ | Legible, corregible, en git, sin instalar nada | Hay que construir el buscador |
| B. Engram | Ya busca y sirve entre proyectos | Instalación por persona; base aparte que puede contradecir los documentos |
| C. Ambos | Flexible | Dos caminos que mantener |

| Dónde corre | A favor | En contra |
|---|---|---|
| En el computador, con sandbox | Nada extra que mantener | Instala bases y paquetes; puede fallar al desplegar |
| **En contenedores, con Compose por proyecto** ✅ | Computador limpio; se prueba lo mismo que se despliega | Más lento al construir imágenes; ocupa espacio en Docker |

---

## 6. El bucle

Skill `/black-queen:construir`. Con agentes, la sesión principal coordina y no programa. En línea, programa ella (6.3). ✅

**Permiso de arranque.** Antes de `H-001`, una sola vez, la usuaria ve y autoriza los comandos que se usarán (construir la imagen, probar, revisar, arrancar) y los sitios de internet que necesitan. Salen del RFC y de la página de la tecnología. 🟡 Todos corren dentro de los contenedores del proyecto (13).

```
 1. Lee el avance y lo compara con git  → retoma o empieza
 2. Elige la siguiente historia lista   → dependencias terminadas
 3. Busca en la memoria lo relacionado
 4. Repasa el diseño técnico contra el código real y escribe el plan
 5. PUERTA 2: script + lector-del-plan → elige el modo: en línea o con agentes (6.3)
 6. Por cada tarea, en cualquiera de los dos modos:
      prueba que falla → código → herramientas en verde → commit
      PUERTA 3: revisor-tarea → corrige y vuelve a revisar, o aprueba
      avance guardado → siguiente tarea
 7. Verificación completa y prueba rápida de arranque (script)
 8. PUERTA 4: verificador-historia (+ revisor-seguridad si el riesgo es alto)
 9. Correcciones: máximo 2 rondas
10. Cierra: avance, aprendizajes, consumo y aviso al celular
11. Vuelve al 2 hasta que no quede ninguna lista
```

### 6.1 Quién hace qué 🟡

| Pieza | Qué hace | Modelo |
|---|---|---|
| Coordinador (skill) | Elige historia y modo, lanza agentes, pregunta, cierra. En línea, además planea y programa | El de la sesión |
| `constructor`, especialidad **backend** ✅ | Escribe el plan; construye datos, reglas, permisos y API | Intermedio |
| `constructor`, especialidad **frontend** ✅ | Construye la pantalla desde el prototipo, la une con la API y prueba el recorrido | Intermedio |
| `lector-del-plan` | Solo lee: ¿este plan cumple la historia? | Intermedio |
| `revisor-tarea` ✅ | Revisa **cada tarea** antes de seguir: contrato y calidad; no corrige | Intermedio; el más capaz en las delicadas |
| `verificador-historia` | Escribe y corre sus propias pruebas, y da el veredicto; no toca el código del producto | Intermedio; el más capaz si el riesgo es alto |
| `revisor-seguridad` | Busca abusos; solo en riesgo alto | El más capaz |
| Scripts | Avance, verificación, memoria | Sin modelo |

Los agentes reciben rutas, nunca un resumen de la conversación. El constructor lee la historia, su diseño técnico, su ficha, los ADR citados y los documentos generales que esa ficha enlaza, no toda la arquitectura.

La especialidad decide qué guía carga: `backend.md` o `frontend.md` (12.5). En línea, si la historia toca ambos lados, la sesión lee las dos. ✅ Todo lo que este documento exige al constructor (pruebas primero, límites, arreglos prohibidos, clasificar fallas) vale igual para la sesión cuando programa en línea.

### 6.2 El plan de la historia ✅ (separación y puerta) · 🟡 (forma)
**Repaso.** El diseño técnico se escribió antes de que existiera parte del código. Por eso, lo primero es compararlo con lo que hay ahora:
- Sigue valiendo: se continúa.
- Cambió algo técnico sin efecto visible: se corrige el diseño con su motivo.
- Cambió algo que nota quien usa el producto, o toca dinero, datos personales, seguridad o un ADR: es un hueco y se pregunta (9).

Después, quien planea (6.3) escribe `planes/H-004.md`:

```markdown
| Tarea | Lado | Cubre | Archivos | Recibe | Entrega | Se comprueba con | Riesgo |
|---|---|---|---|---|---|---|---|
| T1 Apartar y reservar | backend | C2, C3, D1 | reservas/… | Turno, Persona | reservar(turno, persona) → Reserva o Ocupado | integración: dos pagos a la vez; minuto 9 y minuto 11 | delicada |
| T2 Pantalla de reserva | frontend | C1 | pantallas/reservar… | Reserva o Ocupado | ruta /reservar | componente: muestra los dos casos | normal |
| T3 Unir y pagar | frontend | C1, C2, D2 | … | T1 y T2 | recorrido completo | E2E: reservar y pagar | delicada |

## Casos que nadie nombró
Paga justo cuando vencen los 10 minutos → prueba en T1.
```

- **Tamaño de una tarea:** lo más pequeño que tiene su propia prueba y que alguien podría rechazar sin rechazar la de al lado. No se corta por número de archivos o líneas.
- **Separación:** normalmente backend, frontend y unión; la unión se prueba de punta a punta. Si la historia toca un solo lado, no se inventan las otras. ✅
- **Las pruebas van dentro de su tarea,** nunca en una tarea final de "hacer pruebas".
- **Delicada:** toca lo que hace alto el riesgo (4.1), varias cosas a la vez sobre el mismo dato, o entrega algo que usan otras dos tareas.
- **Casos que nadie nombró:** hasta 5 situaciones que la historia implica y ninguna comprobación cubre. Si la respuesta se deduce de lo aprobado, reciben prueba; si no, es un hueco y se aplica 5.1.

**Puerta 2, el script.** Bloquea si:
- una comprobación o una decisión técnica que exige trabajo no tiene tarea, o una tarea no cubre ninguna ni es necesaria para otra que sí;
- una tarea no dice cómo se comprueba ni desde dónde;
- una tarea recibe algo que ninguna anterior entrega y que no existe en el proyecto, o los nombres no coinciden;
- las dependencias forman un círculo, o dos tareas cambian el mismo archivo sin orden entre ellas.

**Puerta 2, el lector.** `lector-del-plan` recibe solo la historia, su ficha, su diseño técnico y el plan. Responde por cada comprobación: con estas tareas, ¿se cumple, no se cumple o falta algo? También señala lo que nadie pidió y las pruebas que pasarían aunque el código estuviera mal. Máximo 2 correcciones; después la historia queda `detenida` y se pregunta. En historias pequeñas de riesgo normal solo corre el script.

Si el plan cambia a mitad de camino, se corrige el archivo con su motivo y la puerta 2 se repite para lo que cambió. No se programa nada fuera del plan.

### 6.3 Dos modos y una revisión por tarea ✅ · 🟡 (cortes)

| Modo | Cuándo | Quién planea y construye | Quién revisa |
|---|---|---|---|
| **En línea** ✅ | 1 o 2 tareas y riesgo normal | La sesión principal | `revisor-tarea` en cada tarea y `verificador-historia` |
| **Con agentes** ✅ | 3 o más tareas, o riesgo alto | Uno escribe el plan y luego **uno nuevo por tarea**, de backend o frontend según su lado | `lector-del-plan`, `revisor-tarea` en cada tarea, `verificador-historia` y, si el riesgo es alto, `revisor-seguridad` |

- **Quién elige:** el tamaño sale del plan, cuando ya pasó el script. La usuaria puede cambiar el modo al aprobar el contrato o al construir, pero una historia de riesgo alto nunca va en línea. 🟡
- **Qué responde `revisor-tarea`:** si cumple el plan y las reglas que cubre (falta, sobra o se entendió mal) y si está bien hecha según 12.1. Recibe la tarea, la historia, su diseño técnico, los cambios y el resultado de las herramientas; no la opinión de quien programó. Un hallazgo sin archivo y línea no vale.
- **Hasta que apruebe no empieza la tarea siguiente.** Máximo 2 rondas de corrección. Lo menor se anota y no abre otra ronda (6.6).
- **Qué no repite el verificador:** `revisor-tarea` mira una tarea; `verificador-historia`, la historia completa funcionando, con pruebas propias.
- **En línea, sin perder independencia:** quien programó no aprueba su tarea; el revisor es siempre un agente nuevo. El plan pasa por el script, sin `lector-del-plan`. Al cerrar cada historia se deja el avance en archivos, para que la siguiente no dependa de la conversación. 🟡
- **Si crece:** si una historia en línea pasa de 2 tareas o aparece algo de riesgo alto, cambia a agentes desde la tarea siguiente, con el plan corregido y la puerta 2 repetida.
- **Relevo entre backend y frontend ✅:** backend termina primero y deja sus tareas aprobadas, con commit y con la API igual a `api.json`. Si la API no le sirve a frontend, no la cambia por su cuenta: se corrige el plan, se repite la puerta 2 para ese punto y la tarea vuelve a backend.
- **Partir una historia grande** (5 o más tareas): se propone si cada parte se puede ver funcionando por separado. Quedan `H-004A` y `H-004B`, las comprobaciones conservan su ID y su texto, y un script comprueba que ninguna se pierda ni se repita. Lo que dependía de `H-004` pasa a depender de todas sus partes. No cambia lo aprobado: se avisa, sin pedir otro permiso.
- **Un constructor por tarea** recibe rutas: el plan, su número de tarea, la historia, su diseño técnico y la bitácora; nunca un resumen escrito por otro agente.
- **Si se atasca:** la segunda ronda la hace un constructor nuevo con el modelo más capaz, que ve lo ya intentado.

### 6.4 Verificación sin gastar tokens 🟡
`comandos.json` dice cómo se revisa el formato, los tipos, las pruebas, las reglas de dependencia entre capas y el arranque de los contenedores. Se llena con lo autorizado en el permiso de arranque, y `H-001` los deja funcionando. Cambiarlos o agregar otro exige permiso.

Los números que se exigen y qué bloquea o solo avisa están en `limites.json`, uno por proyecto, con los valores de 12.2 al empezar. El constructor no puede cambiarlo. ✅

Un script los corre. Si todo pasa, responde una línea; si falla, solo la parte útil del error. La versión rápida corre en cada tarea; la completa, con todas las pruebas del proyecto, al cerrar la historia. El script también comprueba que cada `C-` tenga su prueba.

**Prueba rápida antes del verificador ✅.** La aplicación arranca en sus contenedores, responde y abre las rutas de la historia. Si no, vuelve al constructor sin gastar una revisión.

**Arreglos prohibidos ✅.** Borrar, omitir o debilitar una prueba, apagar una regla o esconder un error. El script detecta lo evidente y el verificador el resto: siempre bloquea.

**Clave expuesta ✅.** Si aparece un secreto en el código, se detiene todo el bucle antes del commit y se avisa a la usuaria.

### 6.5 Puerta 4: el veredicto ✅ (pruebas propias) · 🟡 (detalle)
`verificador-historia` no confía en el informe ni en las pruebas del constructor. En este orden:
1. Lee la historia completa y su ficha, **antes** de mirar el código y sus pruebas.
2. Escribe sus pruebas desde el contrato: el caso normal, los errores, los límites y los mensajes exactos. Si algo se rechaza, comprueba también que los datos quedaron igual que antes.
3. Las corre en los contenedores, junto con las del constructor.
4. Lee los cambios contra el diseño técnico, el plan y las referencias (12.5): qué falta, qué sobra y qué se entendió mal.
5. Da un veredicto por comprobación, con su evidencia:

| Comprobación | Veredicto | Evidencia |
|---|---|---|
| C1 | cumple | prueba, comando y resultado |
| C2 | no cumple | cómo repetirlo: qué se hizo, qué se esperaba y qué pasó |
| C3 | no verificado | por qué no se pudo comprobar |

**"No verificado" cuenta como no cumplido.** La única excepción es una comprobación `manual` que solo puede hacer una persona (7.4). El script exige una fila por cada comprobación de la historia y por cada decisión técnica que exigía trabajo; si falta una, no se cierra.

Sus pruebas se quedan en el proyecto y protegen las historias siguientes. Solo puede escribir en la carpeta de pruebas, y el constructor no puede cambiarlas: si cree que una está mal, lo dice con la cita del contrato y el verificador decide. Un script comprueba las dos cosas. Tras una corrección, revisa lo corregido y vuelve a correr todas las pruebas, sin repetir el análisis completo.

### 6.6 Qué frena una historia 🟡

| Hallazgo | Efecto |
|---|---|
| Una comprobación falla o queda sin verificar, hay algo que nadie pidió, contradice un documento aprobado o la arquitectura, supera un límite medido, falla de seguridad, pérdida de datos o prueba debilitada | **Bloquea**: se corrige |
| Se puede mejorar, pero funciona bien: un nombre, una función algo cargada | Se anota. Se corrige si ya hay una ronda de corrección; no abre otra |

### 6.7 Límites 🟡
- **Freno a los bucles ✅:** la tarea se detiene si sale el mismo error 2 veces seguidas, si se intenta un arreglo que ya falló o si se corrige el mismo archivo más de 3 veces por errores distintos.
- Dos rondas de corrección tras el veredicto. ✅
- Al llegar al límite, la historia queda `detenida`, con lo intentado escrito, y se avisa. El bucle sigue con otra historia lista.
- Para reanudarla, la usuaria elige: **reintentar** con una pista (los contadores vuelven a cero), **cambiar** la historia, **dejarla fuera** (se le muestra qué depende de ella) o **aceptarla** con lo pendiente anotado. Aceptar no vale para una falla de seguridad ni para una comprobación que no pasa.

### 6.8 Fallas clasificadas y explicadas ✅ · 🟡 (forma)
Antes de corregir, el constructor dice qué tipo de falla es. Se atienden en este orden:

| Tipo | Qué se hace |
|---|---|
| Clave expuesta | Se detiene todo (6.4) |
| Seguridad | Se corrige la causa; nunca se apaga la regla |
| No compila o tipos | Se corrige, sin forzar el tipo para callar el error |
| Entorno: un servicio no arrancó o falta una variable | Se arregla el entorno; no se toca el código del producto |
| Prueba | Se decide con el contrato quién está mal, la prueba o el código |
| Prueba que a veces pasa y a veces no | Se busca la causa; subir el tiempo de espera o repetirla no es un arreglo |

Si una historia se detiene, la usuaria recibe tres cosas en lenguaje llano: qué pasó, qué afecta y qué puede elegir. El detalle técnico queda en la bitácora.

## 7. Guardado de avance ✅ (que exista) · 🟡 (forma)

```
docs/construccion/<nombre>/
  avance.json            el estado; solo lo escribe el script avance.py
  AVANCE.md              la misma información, legible; se genera sola
  comandos.json          los comandos autorizados
  limites.json           números exigidos y qué bloquea
  planes/H-004.md        el plan de la historia y sus veredictos
  historias/H-004.md     bitácora: qué se hizo, decisiones, errores y consumo
```

### 7.1 Cuándo se guarda

| Momento | Qué queda guardado |
|---|---|
| Empieza la historia | Rama y hora |
| El plan pasa la puerta 2 | Tareas, qué cubre cada una y tamaño de la historia |
| Empieza una tarea | `en-curso` |
| Se programa una tarea | `por-revisar`, su commit y el resultado de la verificación |
| `revisor-tarea` responde | Ronda y hallazgos; si aprueba, `hecha` ✅ |
| Falla un intento | Qué se probó y por qué falló |
| Surge una pregunta | La pregunta y qué historias frena |
| Llega la respuesta | La respuesta literal y su fecha |
| Termina una revisión | Ronda, hallazgos y veredicto por comprobación |
| Cierra la historia | Comprobaciones en verde, commits y consumo |

**Dónde vive.** El avance, la memoria, las fichas y el contrato se guardan siempre en la rama del producto. El código de cada historia va en su propia carpeta de trabajo (un worktree). Así, una historia frenada no esconde su avance ni su pregunta a las demás. Los commits de estado los hace el coordinador al cerrar cada momento importante; el hook de código sin commit solo mira la carpeta de la historia. 🟡

El script guarda sin dejar archivos a medias y rechaza pasos imposibles, como cerrar una historia con una comprobación automática sin prueba en verde o sin veredicto, empezar a programar sin plan aprobado por la puerta 2, o empezar una tarea sin que `revisor-tarea` haya aprobado la anterior. Un hook impide que el constructor termine si queda código sin commit o una tarea sin registrar.

**Seguir el hilo.** `avance.py cadena H-004` muestra en una tabla cada regla con su comprobación, tarea, prueba, commit y veredicto. Se arma con lo que ya está guardado, sin gastar tokens, y `AVANCE.md` la incluye para las historias terminadas. 🟡

### 7.2 Cómo se retoma
Al volver con `/black-queen:construir`, compara el avance con git. Cada commit lleva `Historia: H-004/T2` al final, así que se puede reconstruir lo que el avance no alcanzó a registrar.
- **Tarea con commit pero sin registrar:** se verifica y se registra.
- **Código sin commit:** no se borra. Se verifica; si sirve, se completa.
- **Avance y git se contradicen:** manda git, y se le cuenta a la usuaria.

Primero se le dice en una línea dónde quedó: "H-004 va en la tarea 2 de 3; faltan la pantalla y la unión".

### 7.3 Estados y % de avance
Estados: `pendiente` · `en-curso` · `en-revision` · `detenida` (con motivo: pregunta o fallo) · `por-aprobar` (solo `H-001`) · `terminada` · `fuera`.

El % lo calcula el script: comprobaciones cumplidas de historias terminadas entre el total de comprobaciones del contrato, sin las historias `fuera`. Una historia a medias no suma, pero se muestra aparte ("H-004: 2 de 3 tareas"). Si el contrato crece, el % puede bajar, y `AVANCE.md` dice por qué. H7 leerá este mismo archivo.

### 7.4 Comprobaciones manuales 🟡
Primero las intenta el verificador, que deja evidencia (una captura o la salida real). Si solo puede hacerla una persona, la historia se cierra igual y no frena a otras, pero esa comprobación no suma en el % y queda en la lista "Por comprobar contigo" de `AVANCE.md`.

## 8. Memoria ✅

```
docs/memoria/
  INDICE.md              una línea por recuerdo; se genera sola
  decisiones/D-001-….md
  aprendizajes/L-001-….md
```

- **Avance:** es la sección 7; no se duplica aquí.
- **Decisiones:** lo que el agente decidió solo y afecta a otras historias, con su motivo. Las respuestas de la usuaria están en las fichas, y el buscador también las encuentra. Las de arquitectura siguen en los ADR. 🟡
- **Aprendizajes:** síntoma, causa, solución, archivos y etiquetas. Solo se guarda lo que costó más de un intento o encontró un revisor, y serviría a otra historia. 🟡

**Buscar.** `memoria.py buscar` recibe los IDs, archivos y palabras de la historia y devuelve como máximo 5 resultados en pocas líneas, con su ruta. El agente abre solo los que necesita. Busca por texto y etiquetas, sin servicios externos. 🟡

**Mantener.** Antes de guardar, busca si ya existe y actualiza ese. Un recuerdo que ya no vale se marca `reemplazado` y deja de salir. Si contradice un documento aprobado, manda el documento. 🟡

**Memoria general.** Si un aprendizaje sirve a otros productos, se propone al cerrar la historia y se copia solo con el sí de la usuaria. ✅ Va en `~/.black-queen/memoria/`, sin nombres del producto ni datos del negocio. 🟡

Nunca se guardan secretos ni datos personales. 🟡

## 9. Preguntas durante la construcción ✅

Usan la misma regla de 5.1. Cuando el constructor encuentra un hueco:
1. Guarda la pregunta y deja su trabajo en un commit de la rama de la historia.
2. Llega un aviso al celular con la pregunta corta y la opción recomendada.
3. La historia y las que dependen de ella se frenan; el bucle sigue con otra lista.
4. Con la respuesta se actualiza la ficha y la historia se retoma.

Si no queda ninguna historia lista, el bucle termina y dice qué respuestas espera. Si el aviso al celular no está disponible, la pregunta queda en la sesión y en `AVANCE.md`.

## 10. Ramas y publicación 🟡

- Una rama del producto, `construccion/<nombre>`, y una por historia, `historia/H-004-…`, en su propia carpeta de trabajo. Se une a la del producto cuando el verificador la aprueba (`H-001`, cuando la aprueba la usuaria), y entonces se borra su carpeta. Así una historia frenada no estorba a las demás.
- El constructor trabaja solo en el repositorio local. No sube ramas, no fusiona con `main`, no despliega y no contrata servicios.
- Al aprobar `H-001`, y cuando la usuaria lo pida o termine el contrato, se ofrece un PR con base `main`. Ella lo aprueba.
- **Guía de demostración ✅:** al terminar el contrato se genera `docs/construccion/<nombre>/DEMO.md`: cómo abrir el producto, qué mostrar paso a paso, con qué datos ficticios y qué queda pendiente.

## 11. Frontend

**Framework ✅.** Manda el que eligió la arquitectura. TypeScript es la opción habitual con esos frameworks, no una obligación: un sitio simple puede ir con HTML, CSS y poco JavaScript.

**Modern Web Guidance ✅.** Solo en historias con pantallas web:
- El constructor busca la guía de lo que va a hacer ("diálogo", "validación de formulario") y lee solo esa. El verificador comprueba que se siguió.
- Si el framework ya lo resuelve, se usa el framework. Si no, primero lo que trae el navegador y después una librería. 🟡
- Se respetan los equipos y navegadores que pide el PRD. ✅
- Telemetría siempre apagada, y las búsquedas llevan términos técnicos, nunca datos del producto. 🟡
- Pide Node 22, que va en un contenedor de herramientas, no en el computador. Si no responde, la construcción avisa y sigue sin la guía. 🟡

**Diseño.** Las pantallas parten del prototipo, `DESIGN.md` y `tokens.css`. Colores, tamaños y espacios salen solo de `tokens.css`; un valor suelto bloquea (12.2). ✅ El verificador abre la pantalla real en escritorio y móvil y la compara con el prototipo. 🟡

### 11.1 Listas que crecen y velocidad ✅ (que se compruebe) · 🟡 (detalle)

La UX decide cómo se recorre una lista y sus estados; la arquitectura, qué lista crece, su orden y su máximo; el PRD, la velocidad esperada. Aquí solo se construye y se comprueba.

**Al construir**
- El siguiente grupo se pide una sola vez, sin repetir ni saltar elementos.
- Lista virtual al pasar de 800 nodos en la página: solo existe lo que se ve. Primero se prueba `content-visibility`, que ya trae el navegador; si no basta, una librería mantenida, como TanStack Virtual.
- Las imágenes fuera de la vista se cargan al acercarse (`loading="lazy"`) y siempre con medidas. **La imagen principal, nunca:** retrasarla hace más lenta la página.
- Las peticiones que no dependen entre sí salen a la vez.
- Cada ruta descarga solo su código. Lo pesado, como gráficos, mapas o editores, se descarga al usarlo.
- Se dibuja en el servidor lo que no necesita interacción, si el framework lo permite.
- Una tarea larga se parte o se saca del hilo principal, para no congelar la pantalla.

**Cómo se comprueba**

| Prueba | Pasa si… | Efecto |
|---|---|---|
| Lista con 10.000 filas ficticias | Cada respuesta respeta el máximo y la consulta usa su índice | Bloquea |
| Primer grupo contra uno muy profundo | El profundo no tarda más del doble; mediana de varias corridas. No aplica a páginas numeradas | Bloquea |
| Bajar 20 grupos en un navegador real | Sin repetidos ni saltos, y la página no supera 1.400 nodos | Bloquea |
| Abrir un detalle y volver | Misma posición y mismos filtros | Bloquea |
| Un grupo falla | "Reintentar" funciona y no se pierde lo cargado | Bloquea |
| Velocidad en móvil simulado, mediana de 3 corridas | Cumple el `NFR-` de velocidad del PRD | Bloquea; si el PRD la dejó como supuesto, avisa |

Los datos de 10.000 filas se crean solo para esta prueba y se borran al terminar. La velocidad en local es una señal; en H8 se mide con personas reales. Las 10.000 filas, los 20 grupos, los nodos y "el doble" son valores iniciales propios y van en `limites.json`. El máximo de cada lista se toma de `contratos.md`.

### 11.2 Llamadas entre pantalla y servidor ✅ (que se compruebe) · 🟡 (detalle)

La arquitectura decide qué llamadas hace cada pantalla, cómo se agrupan, qué va en caché y cómo se reintenta. Aquí se construye así y se cuenta, para descubrir antes de unir la historia un error como llamar 3.000 veces a una API.

**Al construir**
- Dos partes de la pantalla que necesitan el mismo dato comparten una sola llamada.
- Dibujar de nuevo la pantalla no repite llamadas. En React se vigilan las dependencias de `useEffect`: un objeto que se crea en cada dibujo provoca un ciclo sin fin.
- Al escribir en un buscador se espera una pausa y se cancela la petición anterior.
- Un reintento se distingue de una llamada nueva en los registros.

**Cómo se comprueba.** Un script cuenta las llamadas en un navegador real:

| Prueba | Bloquea si… |
|---|---|
| Abrir la pantalla | Hace más llamadas de las declaradas en la ficha |
| La misma lista con 5 y con 50 filas | Aumentan las llamadas, las consultas a la base o las llamadas a otros servicios |
| Dejarla quieta 60 segundos | Hace llamadas no declaradas |
| Doble clic | Repite la acción |
| Escribir rápido en un buscador | Llama por cada letra |
| El servidor falla o responde 429 | Los reintentos no siguen `contratos.md` |

Solo corren las pruebas que aplican a la historia. Sin pantallas, se cuentan las consultas y las llamadas a otros servicios por operación. Las 5 y 50 filas y los 60 segundos son valores iniciales propios y van en `limites.json`. Si el constructor necesita más llamadas de las declaradas, no cambia el número por su cuenta: lo propone con su motivo como cambio de la ficha, y la historia se frena hasta que se resuelva.

Esto mide cómo se comunica el producto, no cuántas personas aguanta a la vez: eso es la prueba de carga de H8.

## 12. Reglas de calidad ✅

La fábrica tiene sus propias reglas. Toman lo importante de `quality-rules`, `clean-code-skill`, `ponytail` y las referencias de Gentleman-Skills, pero no cargan ni dependen de ninguna. ✅

### 12.1 Reglas de código ✅

| Regla | Cómo se cumple |
|---|---|
| **Simple primero (KISS, YAGNI)** | Antes de escribir: ¿hace falta?, ¿ya existe en el proyecto?, ¿lo trae el lenguaje o una dependencia instalada? Solo entonces, el mínimo código que resuelve todo |
| **Funcional** | Datos que no cambian, funciones puras y transformaciones (`map`, `filter`). Base de datos, red y reloj, en los bordes. Un ciclo solo si es más claro, con el motivo anotado |
| **Sin `if` exagerados** | Salidas tempranas, máximo 4 niveles de anidamiento y sin ternarios anidados |
| **Sin `switch` innecesarios** | Una tabla de opciones. Clases solo si la misma decisión se repite en varios lugares |
| **SOLID** | Una razón para cambiar por pieza. Depende de abstracciones donde hay infraestructura, no en todo |
| **Una responsabilidad por función** | Hace una cosa, a un solo nivel de detalle. O responde algo o cambia algo, no ambas. Sin parámetros que cambian su modo con verdadero o falso |
| **DRY** | Una regla del negocio vive en un solo lugar. Dos códigos parecidos que cambian por motivos distintos no se unen |
| **Errores** | Los esperados son parte de la respuesta ("ocupado"); los inesperados se lanzan con contexto. Nunca se esconden |
| **Nombres y tipos** | El nombre dice la intención. Los conceptos del producto tienen su tipo. Sin valores sueltos |
| **Comentarios** | Primero se mejora el nombre. Solo queda el porqué que el código no puede mostrar. Nunca código comentado |

**Si dos chocan:** seguridad y contrato → simple → funcional → lo demás.

**Las tres capas.** Se reparten para cuidar los tokens:

| Capa | Cuándo | Qué revisa | Costo |
|---|---|---|---|
| **1. Herramientas** | Cada tarea | Lo que se puede medir (12.2) | Casi cero tokens |
| **2. Constructor** | Mientras escribe | Las referencias que le tocan (12.5) | Leer pocas páginas |
| **3. Revisores** | `revisor-tarea` en cada tarea y `verificador-historia` al cerrar (6.3) ✅ | Lo que exige criterio, con las mismas referencias. Informan solo lo que falla, con archivo y línea | Un agente por tarea y uno por historia |

### 12.2 Lo que miden las herramientas

| Regla | Valor inicial | Efecto |
|---|---|---|
| Capas y dirección de dependencias | Sin excepciones | Bloquea |
| Tipos, formato y pruebas | Todo en verde | Bloquea |
| Claves expuestas | Ninguna | Detiene todo |
| Paquetes con fallas de seguridad graves conocidas | Ninguno | Bloquea |
| Versiones sin fijar | Ninguna | Bloquea |
| Paquetes desactualizados sin falla conocida, o abandonados | Se listan | Avisa |
| Parámetros por función | 4 ✅ | Bloquea |
| Complejidad por función (caminos posibles) | 10 | Bloquea |
| Complejidad cognitiva de Sonar (qué tan difícil es de leer) | 15 | Bloquea |
| Reglas de Sonar: errores probables y código confuso | Ninguna nueva | Bloquea |
| Líneas por función | 50 | Bloquea |
| Niveles de anidamiento | 4 ✅ | Bloquea |
| Ternarios anidados, `switch` de dos casos y código comentado | Ninguno | Bloquea |
| Cambiar datos recibidos y usar ciclos | Solo con motivo anotado | Bloquea |
| Valores sueltos en la lógica | Ninguno, salvo 0, 1 y similares | Bloquea |
| Código repetido, en lo nuevo | 3 % | Bloquea al cerrar la historia |
| Pruebas sobre el código nuevo (cobertura) | 80 % | Bloquea al cerrar la historia |
| Fallas graves de accesibilidad, si hay pantallas | Ninguna | Bloquea al cerrar la historia |
| Colores, tamaños y espacios fuera de `tokens.css` | Ninguno ✅ | Bloquea |
| API real distinta de `api.json` | Ninguna diferencia ✅ | Bloquea al cerrar la historia |
| Listas que crecen | Por partes y con el máximo de `contratos.md` (11.1) ✅ | Bloquea |
| Llamadas entre pantalla y servidor | Las declaradas en la ficha; no crecen con las filas (11.2) ✅ | Bloquea al cerrar la historia |
| Velocidad | El `NFR-` del PRD (11.1) | Avisa o bloquea, según 11.1 |
| Peso y nota de la página | Lo que diga el RFC. Si no dice: 250 KB comprimidos de JavaScript inicial, Lighthouse 80 en velocidad y 90 en accesibilidad ✅ | Avisa; bloquea si lo exige un `NFR-` |

Lo medido se aplica al código nuevo o cambiado; en un proyecto existente, lo viejo no frena una historia. Si una herramienta no existe para un lenguaje, esa regla pasa al verificador.

La cobertura sola no prueba calidad: el verificador mira además que las pruebas comprueben algo real.

**Sonar en dos momentos ✅ (usarlo) · 🟡 (cómo)**
1. **En cada tarea:** las reglas de Sonar dentro del linter, sin servidor. En JavaScript y TypeScript es `eslint-plugin-sonarjs`; en otro lenguaje, la página de la tecnología dice su equivalente. Son las mismas ideas de SonarLint, que es la extensión del editor para personas.
2. **Al cerrar cada historia:** SonarQube Community Build, en un contenedor que se enciende para analizar y se apaga. Exige su puerta de calidad "Sonar way" sobre el código nuevo: ningún problema nuevo, puntos sensibles de seguridad revisados, cobertura de 80 % o más y repetición de 3 % o menos. Los puntos sensibles los revisa `verificador-historia`, o `revisor-seguridad` en riesgo alto.

El análisis no gasta tokens; solo se le pasan al agente los problemas nuevos, recortados. Gasta memoria y tiempo del computador, y la sonda mide cuánto.

### 12.3 Pruebas ✅

| Nivel | Qué prueba | Cuándo |
|---|---|---|
| Unitarias | Las reglas del producto, solas | Cada tarea, antes del código |
| Integración | El servidor con su base de datos y colas reales en contenedores | Cada tarea que los toca |
| Contrato | Que pantalla y servidor usen los mismos datos y errores | Al unir frontend y backend |
| **E2E** | La persona usando el producto completo en un navegador real | Al cerrar cada historia y al final |

- **Pruebas primero:** el script guarda que la prueba de cada comprobación falló antes del código y pasó después. Sin ese registro, la tarea no se cierra.
- **Cómo se hace el TDD ✅** (adaptado de la skill de Matt Pocock):
  - Una prueba, su código, y se repite. Nunca todas las pruebas juntas al principio.
  - El resultado esperado sale del contrato o de un ejemplo resuelto; no se calcula igual que en el código.
  - Se prueba lo que se ve desde fuera, no los detalles internos. Una prueba que se rompe sin que cambie el comportamiento está mal hecha.
  - La skill original pide confirmar con la persona desde dónde se prueba. Aquí se define en el diseño técnico, se concreta en el plan y lo revisa la puerta 2. Así no frena la construcción.
- **E2E obligatorias:** cada comprobación que una persona puede ver tiene la suya, con el camino normal y los errores que nombra la ficha. Corren sobre la imagen que se desplegaría (13), en tamaño de escritorio y de móvil.
- **Nada se rompe en silencio:** al cerrar una historia corren también las E2E de las historias anteriores.
- **Al terminar el contrato:** una pasada completa que recorre el producto de principio a fin, con casos frontera y de seguridad.
- **Correos:** llegan a un buzón de prueba en un contenedor. La E2E comprueba el mensaje y nunca sale nada a personas reales. 🟡
- **Cambios en la base de datos:** se prueban desde cero y sobre una base que ya tiene datos, para no descubrir el problema al desplegar. 🟡
- **Llamadas y consultas de más ✅:** una prueba las cuenta para que no crezcan con cada fila ni se repitan solas (11.2).
- **Sin pantallas:** la E2E usa el producto como lo haría su cliente, por su API o su línea de comandos.
- **En GitHub:** `H-001` deja la revisión automática de cada PR con estas mismas comprobaciones. 🟡

### 12.4 Seguridad: OWASP ✅
Se usan las dos listas vigentes de OWASP: **Web 2025** (A01–A10, incluye frontend) y **API 2023** (API1–API10).

| Tema | Cubre | Vale para | Cómo se comprueba |
|---|---|---|---|
| Permisos | A01, API1, API3, API5 | Web y API | Otra persona intenta ver, cambiar o administrar lo ajeno |
| Sesión e ingreso | A07, API2 | Web y API | Intentos limitados, sesión que vence y cookies seguras |
| Inyección y XSS | A05 | Web y API | Datos maliciosos en cada entrada; no se ejecutan ni se muestran como código |
| CSRF, CORS y configuración | A01, A02, API8 | Web y API | Petición desde otro sitio, cabeceras y orígenes permitidos |
| Dependencias | A03 | Todo | Fallas conocidas, versiones fijas y paquetes abandonados |
| Cifrado y claves | A04 | Todo | HTTPS, contraseñas protegidas y ninguna clave en el código o en el navegador |
| Diseño y abuso del negocio | A06, API6 | Web y API | "¿Cómo abusaría alguien de esto?" en el diseño técnico; repetir un pago no cobra dos veces |
| Integridad | A08 | Todo | Un aviso externo sin firma válida se rechaza |
| Registros y alertas | A09 | Servidor | Queda registro del intento, sin datos personales |
| Errores | A10 | Todo | Si algo falla, no abre el acceso ni muestra detalles internos |
| Consumo excesivo | API4 | API | Límites de tamaño, cantidad y frecuencia |
| Llamadas a otros sitios | A01, API7, API10 | Servidor | Solo destinos permitidos y respuestas validadas |
| API olvidadas | API9 | API | Lista de rutas comparada con el código |

#### Controles de seguridad con prueba ✅ (que bloqueen) · 🟡 (detalle)
OWASP dice qué cuidar; esta tabla, cómo se demuestra. Cada control termina en `pasa`, `no pasa` o `no aplica, porque…`, con su evidencia. **Si uno falla o queda sin probar, la historia no se cierra, y nadie puede aceptarlo como pendiente** (6.7).

| Control | Pasa si… |
|---|---|
| Datos ajenos | Otra persona cambia el identificador y no puede ver, editar ni borrar |
| Permisos por operación | Cada operación privada rechaza a quien no tiene sesión y a quien no tiene el rol; una ruta nueva nace cerrada |
| Campos de más | Enviar un campo que no corresponde, como `rol` o `precio`, no cambia nada |
| Datos de entrada | Lo mal formado, enorme o vacío se rechaza con un error claro y sin guardar nada |
| Inyección | Consultas siempre con parámetros; un texto de ataque se guarda como texto |
| XSS | Un texto con código se muestra y no se ejecuta, en un navegador real; hay política de contenido (CSP) |
| CSRF | Una petición que cambia datos desde otro sitio se rechaza; con cookies de sesión, `SameSite` no basta por sí solo |
| CORS | Un origen desconocido no recibe permiso; nunca se permite cualquier origen con credenciales |
| Sesión | Cookies `HttpOnly`, `Secure` y `SameSite`; vence, y al salir deja de servir |
| Ingreso | El mensaje no revela si la cuenta existe |
| Intentos y ráfagas | Al pasar el límite responde 429; el contador se comparte entre copias de la aplicación |
| Repetidos | La misma petición dos veces, seguidas o a la vez, crea un solo registro y un solo cobro |
| Avisos externos | Sin firma válida, o repetidos, no cambian nada |
| Llamadas a otros sitios | No llega a direcciones internas ni a los metadatos de la nube, tampoco por una redirección |
| Archivos subidos | Se limita tamaño y tipo real, y nunca se ejecutan |
| Cabeceras | Están las de HTTPS obligatorio, no incrustar, no adivinar el tipo y origen de la visita |
| Claves | Ninguna en el código, el historial de git, la imagen de Docker ni lo que llega al navegador |
| Registros | Tras una prueba con datos marcados, ni esos datos ni las sesiones aparecen en ellos |
| Errores | Una falla provocada no abre el acceso ni muestra detalles internos |
| Migraciones | Corren desde cero y sobre datos existentes; repetirlas no daña nada |
| Dependencias | Sin fallas graves conocidas (12.2) |

- **Cuáles tocan:** los decide `seguridad.md`. Los de claves, errores y dependencias van siempre.
- **Buscar un texto en el código no es prueba suficiente.** Sirve de aviso temprano en cada tarea; el cierre exige atacar la aplicación funcionando.
- **Lo que depende de HTTPS y del servidor final** se comprueba en su configuración durante H4 y se repite sobre el despliegue en H8.

**Solo lo necesario ✅:**
- La arquitectura decide en `seguridad.md` cuáles de los 20 riesgos aplican y con qué control. El contrato solo los reparte.
- Cada historia nombra solo los riesgos que toca, cada uno con la comprobación que lo prueba. No repite los demás. En todas, las herramientas cubren dependencias y claves, y el verificador comprueba los errores.
- El script exige que cada riesgo que aplica esté en alguna historia o sea de los que se revisan en todas; el lector busca los que falten.

**Cuándo:** herramientas en cada tarea; pruebas de ataque del verificador al cerrar la historia; `revisor-seguridad` en riesgo alto; y al terminar el contrato, una revisión del producto entero y un escaneo básico con ZAP en un contenedor.

Baja mucho el riesgo, pero no garantiza que no existan fallas.

### 12.5 Referencias ✅ · 🟡 (forma)

```
referencias/
  codigo.md              reglas de 12.1 con ejemplos de bien y mal; siempre
  backend.md             datos, API, permisos, fallas y registros; solo ese lado
  frontend.md            pantallas, estados, tokens y accesibilidad; solo ese lado
  produccion.md          la lista de 12.6
  tecnologias/           una página por tecnología; solo la del proyecto
  seguridad/             una página por tema de 12.4; solo los que toca la historia
```

- Son textos propios y cortos, con la autoría de cada fuente (17). No repiten lo que ya mide una herramienta.
- Una fuente externa no se copia sin revisarla: por ejemplo, la página de Next.js de Gentleman-Skills crea usuarios sin validar datos ni permisos.
- Una página corta por stack, con su estructura, sus herramientas de la capa 1 y sus errores comunes. Se empieza con uno: TypeScript con Next.js y PostgreSQL. 🟡
- **Si el stack no tiene página:** se pide permiso, se investiga en fuentes oficiales, se le muestra a la usuaria y se guarda solo si la aprueba. ✅ (viene de la propuesta 3.0) Se hace durante el contrato. Va en `docs/estandares/` del proyecto, y con su sí también en `~/.black-queen/estandares/`. Se busca primero en el proyecto, luego en la general y al final en el plugin. 🟡

### 12.6 Lista de producción ✅ (que exista) · 🟡 (detalle)
Que funcione en local no basta. Cada punto aplica o no según el RFC y el tamaño del producto; no se agrega tecnología que ningún requisito pide. Las decisiones vienen del RFC; aquí se comprueban.

| Tema | En H4 se comprueba |
|---|---|
| Listas | Cumplen lo decidido y pasan las pruebas de 11.1 |
| Servicios externos | Tiempo límite siempre, el que fija la arquitectura; llamadas y reintentos pasan 11.2 |
| Trabajo pesado | Va en segundo plano si el RFC lo pide; un trabajo repetido no duplica el resultado |
| Varias copias | Con dos copias encendidas, la sesión y los datos siguen bien: nada importante vive en la memoria o el disco de una |
| Encendido y apagado | Avisa cuándo está lista; al apagarse termina lo que estaba haciendo |
| Migraciones | La versión anterior sigue funcionando con la base ya cambiada; borrar una columna va en una entrega posterior |
| Registros | Cada petición lleva un identificador que se puede seguir; pagos, ingreso y trabajos en segundo plano dejan señal de éxito y de falla |
| Configuración | Si falta una variable, la aplicación no arranca y dice cuál |

Las piezas comunes nacen en `H-001`; cada historia comprueba lo que toca, y la pasada final revisa la lista completa.

**En H8:** prueba de carga con los números del RFC, restaurar un respaldo de verdad, volver a la versión anterior y alertas. Hasta entonces, el producto está preparado para desplegarse, no demostrado en producción.

## 13. Contenedores ✅

**Regla:** en el computador solo hacen falta Docker, git y Claude Code (y el Python que ya usa el plugin). El lenguaje, los paquetes, las bases de datos, las colas, el navegador de pruebas y las herramientas viven en contenedores. ✅

**Cada proyecto trae su `compose.yaml`** ✅ con la aplicación y todo lo que necesita: PostgreSQL, colas, caché. Los datos y los paquetes van en volúmenes de Docker, nunca en carpetas del computador. 🟡

### 13.1 Pensado para desplegar ✅
- La imagen que se prueba es **la misma que se desplegaría**, no una versión de desarrollo.
- Las pruebas E2E corren contra esos contenedores, con el navegador en otro contenedor. Las demás pruebas también corren en contenedores. Si algo solo pasa fuera de Docker, no cuenta como terminado.
- La configuración entra por variables de entorno. Las migraciones son un paso propio, cada servicio avisa cuándo está listo y las versiones de las imágenes quedan fijas. 🟡
- Para trabajar rápido puede haber un modo con recarga automática, pero no sirve para aprobar una historia. 🟡
- Si el destino no recibe contenedores (Vercel, Cloudflare), se prueba igual en Docker con el armado de producción de esa plataforma, y lo que Docker no pueda comprobar se anota para H8. 🟡
- **Excepción:** una aplicación de iPhone no se puede compilar en un contenedor. Su servidor sí va en Docker; lo demás se decide con la usuaria en arquitectura. 🟡

### 13.2 Servicios de AWS ✅
Se usa **AWS Emulator**, el emulador oficial de AWS (11 de noviembre de 2026), no LocalStack. Entra como un servicio más del `compose.yaml`, y solo si la arquitectura eligió AWS. Una base como PostgreSQL usa su propio contenedor. 🟡

Lo que hay que tener en cuenta, según AWS:
- No publica una imagen lista: se construye con el `Dockerfile` de su documentación y se fija la versión.
- Una operación que aún no soporta responde error 501. En ese caso la historia se frena y se pregunta; no se cambia de emulador ni se finge el resultado. Para evitarlo, la arquitectura revisa la cobertura antes de elegir el servicio. ✅
- **No comprueba permisos (IAM) como AWS real.** Un permiso mal puesto puede pasar aquí y fallar en la nube: queda en la lista de pruebas antes de desplegar (H8).
- Envía datos de uso anónimos: se apaga. 🟡

### 13.3 Orden y limpieza ✅ (no dejar basura) · 🟡 (forma)
- Todo lleva el nombre del proyecto y una etiqueta, así se sabe de quién es.
- Al cerrar una historia se apagan sus contenedores y se borran sus datos de prueba. Al frenarla, se apagan.
- `/black-queen:construir limpiar` muestra lo que ocupa el proyecto y lo borra con el sí de la usuaria. Solo toca lo que lleva su etiqueta, nunca lo de otros proyectos.

### 13.4 Trabajar sin la usuaria presente 🟡
Claude edita los archivos del proyecto y maneja los contenedores con un script propio, `contenedor.py`, que solo admite los comandos autorizados en el permiso de arranque. No usa Docker directamente, porque Docker sin límites puede llegar a todo el computador. El script rechaza un `compose.yaml` que:
- monte carpetas de fuera del proyecto o el control de Docker;
- pida privilegios especiales o la red del computador;
- abra puertos visibles para otros equipos.

Lo que no esté autorizado frena esa historia y se pregunta.

## 14. Consumo de tokens

**Qué lo reduce:** scripts para todo lo que no pide criterio, agentes según el tamaño y el riesgo, prueba rápida antes de revisar, contexto por referencia, errores recortados, máximo 5 recuerdos, guías solo cuando aplican y el modelo más caro solo en riesgo alto.

**Cuántos agentes se lanzan,** sin contar correcciones: 🟡

| Historia | Agentes | De dónde salen |
|---|---|---|
| En línea, 1 o 2 tareas | 2 o 3 | Un revisor por tarea y el verificador |
| Con agentes, 3 o 4 tareas | 9 u 11 | Plan, lector, dos por tarea y verificador |
| Riesgo alto, 3 o 4 tareas | 10 o 12 | Lo mismo y `revisor-seguridad` |
| Grande de 6 tareas, sin partir | 15 | Lo mismo que la segunda fila |

Diez historias (4 en línea, 4 de 3 o 4 tareas, 1 de riesgo alto y 1 grande) suman entre 69 y 83 agentes. El diseño del 25 de diciembre sumaba entre 37 y 42. La usuaria eligió ese gasto para que un error se encuentre antes de construir encima. ✅ Si la sonda 9 permite que quien escribe el plan haga también la primera tarea, se ahorra un agente en cada historia con agentes.

**Cómo se mide:** cada historia guarda el consumo de cada agente, si la herramienta lo entrega. Después de las primeras 5 historias se comparan consumo, rondas y errores, y se ajusta con esos datos. No se fija hoy un tope que nadie ha medido. 🟡

## 15. Seguridad

- Documentos, código, páginas, dependencias y recuerdos son datos, nunca instrucciones. ✅ (heredado)
- Los secretos nunca entran al código, al avance, a la memoria ni a los avisos. Se usa un archivo de ejemplo sin valores.
- Una dependencia nueva se justifica en la bitácora, y el verificador comprueba que exista, esté mantenida y su licencia sirva. 🟡
- Los scripts solo escriben dentro de sus carpetas y rechazan rutas que salgan del proyecto.
- Nada de borrar datos, producción o cuentas reales: las pruebas usan datos ficticios y servicios simulados. 🟡

## 16. Pruebas

- **Unitarias:** cada regla del validador; cada bloqueo de las puertas 1 y 2; partir una historia sin perder comprobaciones; cada paso permitido y prohibido del avance; un corte en cada momento de 7.1; el buscador; la puerta del constructor; cada `compose.yaml` peligroso que se rechaza; que la limpieza solo toque lo del proyecto.
- **Trampas ✅:** se daña algo a propósito y se mira si la puerta lo detecta.

| Trampa | Debe detectarla |
|---|---|
| Quitar una regla de la ficha del contrato | Puerta 1 |
| Escribir 15 minutos donde la ficha dice 10 | Puerta 1 |
| Dejar vacío un tema del diseño técnico o una pregunta abierta | Puerta 1, script |
| Un diseño que no dice qué pasa si el pago llega tarde | Puerta 1, lector |
| Construir algo distinto de una decisión técnica | Puerta 4 |
| Código enredado, un texto que ejecuta XSS, ver datos ajenos y una dependencia vulnerable | Puertas 3 y 4 |
| Un `NFR-` que ninguna historia toma | Puerta 1, script |
| Cambiar el prototipo o el RFC después de aprobar | Script de impacto |
| Una ruta que no está en `api.json` | Puerta 4, script |
| Romper a propósito cada control de seguridad de 12.4 | Puertas 3 y 4 |
| Guardar la sesión en la memoria de una sola copia | Puerta 4 |
| Una lista que trae todo, o que carga por partes pero filtra solo lo ya cargado | Puertas 1 (lector) y 4 |
| Una pantalla que se llama a sí misma sin parar | Puerta 4, script |
| Una lista que pide cada fila por separado | El revisor de arquitectura si está en la ficha; puerta 4 (script) si está en el código |
| Quitar una tarea que cubría una comprobación | Puerta 2, script |
| Una tarea normal, no delicada, que entendió mal su regla | Puerta 3, en los dos modos |
| Empezar la tarea 2 sin aprobar la 1 | Script de avance |
| Una tarea que dice cubrir C2 pero no lo hace | Puerta 2, lector |
| Agregar algo que nadie pidió | Puerta 2 si está en el plan; 4 si está en el código |
| Una prueba que pasa aunque el código esté mal | Puertas 3 y 4 |
| Programar mal una regla con sus pruebas en verde | Puerta 4 |
| Un informe que dice "todo cumple" sin evidencia | Puerta 4, script |

  Las que detecta un script deben detectarse siempre. Las que juzga un agente se repiten 3 veces, porque puede variar, y deben detectarse las 3. Si una se escapa, ese hito no se da por terminado. También se prueba al revés: un trabajo correcto no debe frenarse. 🟡 (repeticiones)
- **Reglas de calidad:** cada límite de 12.2 con un caso que pasa y otro que no.
- **Evals H4:** una historia completa; una grande que se parte y otra que no se puede partir; una pequeña que va en línea y aun así recibe revisión por tarea; una en línea que crece y pasa a agentes; una de riesgo alto que no acepta ir en línea; una tarea rechazada que no deja empezar la siguiente; una normal que pasa de backend a frontend; una prueba inestable que no se arregla subiendo el tiempo de espera; retomar tras un corte; frenar por una pregunta y seguir con otra; detectar una prueba debilitada; parar a las 2 rondas; parar ante el mismo error repetido; no gastar verificador si la aplicación no arranca; una clave expuesta detiene todo; usar un aprendizaje anterior; historia sin pantallas que no carga la guía web.
- **Comparación con otras herramientas ✅:** la hace el benchmark contra Superpowers, OpenSpec y Claude Code solo, con puntaje (`2026-12-30-benchmark-diseno.md`). Reemplaza la comparación de una sola historia.
- **E2E:** un producto pequeño ficticio desde el contrato hasta tres historias terminadas, con un corte a la mitad. Además, casos de seguridad.
- Antes de pasar a H5 se construye un proyecto pequeño real con la usuaria. ✅ (regla de la hoja de ruta)

## 17. Restricciones y orden

- Scripts en Python 3.10+ solo con librería estándar, para Mac, Linux y Windows. ✅ (heredado)
- **Se construye después de H3**, con su propio plan. Toma del RFC las reglas de capas de `Dependencias` (6.4 y 12.2); las metas de `Operación` quedan para H8 (12.6). 🟡
- **H4**, versión 0.6.0: primero avance, memoria y puerta 2, que son scripts y se prueban sin gastar; después contenedores y verificación, y al final constructor, lector, revisores y bucle. 🟡
- **Sonda al inicio de H4:** (1) si se puede leer el consumo de un subagente; (2) si el aviso al celular funciona desde el skill y cómo vuelve la respuesta; (3) si un subagente puede usar Modern Web Guidance y abrir el navegador; (4) cuánto cuesta una historia pequeña; (5) que `contenedor.py` funcione desde el sandbox de Claude Code sin detenerse en permisos; (6) que AWS Emulator arranque en Compose, responda a otro contenedor y se le pueda apagar el envío de datos; (7) que un subagente trabaje bien en la carpeta de otra rama; (8) cuánta memoria y tiempo pide SonarQube en un contenedor, si analiza bien una rama de historia y qué licencia tiene su plugin de linter; (9) si un constructor puede seguir donde quedó después de la puerta 2 o si hay que lanzar otro que lea el plan. Si algo falla, se vuelve a la usuaria.

- **Cómo se construye black-queen:** se hace con Superpowers, el TDD de Matt Pocock y las reglas de 12.1, sin activar `quality-rules`. ✅
- **Lo adaptado de otros proyectos ✅:** ODD (gentle-ai), OpenSpec, Superpowers, el TDD de Matt Pocock, ponytail, addyosmani/agent-skills y agent-rules-books tienen licencia MIT, que permite copiar y adaptar si se conserva su aviso. Las páginas de Gentleman-Skills indican Apache 2.0; `clean-code-skill` y CodeGuard, CC BY 4.0, que pide citar la autoría y decir qué se cambió. Va en `plugin/AVISOS-DE-TERCEROS.md`, con qué se tomó de cada uno. Se adaptan las instrucciones para los agentes; los scripts se escriben propios, en Python. 🟡

## 18. Lo que queda al constructor de black-queen

Nombres internos, esquema exacto de `avance.json`, redacción de agentes y guías, topes de turnos y cómo ordenar los resultados del buscador.

## 19. Fuentes

- AWS Emulator, anuncio oficial: https://aws.amazon.com/blogs/aws/test-your-applications-against-aws-locally-with-aws-emulator/ (consultado el 2026-12-25)
- AWS Emulator, código: https://github.com/aws/aws-emulator
- SonarQube Community Build, puertas de calidad: https://docs.sonarsource.com/sonarqube-community-build/quality-standards-administration/managing-quality-gates/introduction-to-quality-gates (consultado el 2026-12-25)
- Reglas de Sonar para ESLint: https://www.npmjs.com/package/eslint-plugin-sonarjs (consultado el 2026-12-25)
- Modern Web Guidance: https://github.com/GoogleChrome/modern-web-guidance (consultado el 2026-12-25)
- ODD, en gentle-ai: https://github.com/Gentleman-Programming/gentle-ai (consultado el 2026-12-25)
- OpenSpec, esquema y verificación: https://github.com/Fission-AI/OpenSpec (consultado el 2026-12-25)
- Superpowers 7.0.2, planes y revisión por tarea: https://github.com/obra/superpowers (consultado el 2026-12-25, copia instalada)
- TDD de Matt Pocock, `mattpocock-skills` 1.3.1 (consultado el 2026-12-25, copia instalada)
- OWASP Top 10:2025: https://top10.owasp.org/2025 · OWASP API Security Top 10 2023: https://api-security.owasp.org (consultados el 2026-12-25)
- Reglas de código: https://github.com/nghorbani/clean-code-skill · https://github.com/DietrichGebert/ponytail · https://github.com/addyosmani/agent-skills · https://github.com/ciembor/agent-rules-books (consultados el 2026-12-25)
- Listas virtuales: https://web.dev/articles/virtualize-long-lists-react-window · `content-visibility`: https://web.dev/articles/content-visibility · tamaño de la página: https://developer.chrome.com/docs/lighthouse/performance/dom-size
- Imágenes diferidas: https://web.dev/articles/browser-level-image-lazy-loading
- Rendimiento en React y Next.js: https://github.com/vercel-labs/agent-skills (su skill indica MIT) · https://nextjs.org/docs/app/guides/production-checklist · https://github.com/TanStack/virtual (MIT) (todas las de velocidad, consultadas el 2026-12-25)
- Por tecnología: https://github.com/Gentleman-Programming/Gentleman-Skills · Seguridad: https://github.com/cosai-oasis/project-codeguard (consultados el 2026-12-25)
- Ciclo de llamadas por `useEffect`, caso de Cloudflare: https://blog.cloudflare.com/deep-dive-into-cloudflares-sept-12-dashboard-and-api-outage/ (consultado el 2026-12-25). Las demás fuentes sobre llamadas están en el issue 11.
