# black-queen — Diseño del contrato (H3) y el constructor (H4)

Fecha: 2026-12-25
Estado: **aprobado por la usuaria el 2026-12-25.** Nada construido. Lo que toca definir en PRD, UX y arquitectura salió de aquí a los issues 11 a 14, que van antes del plan de H3 (17). H3 lo recibe y H4 lo comprueba.
Respaldo: hoja de ruta en `docs/research/2026-12-04-software-factory-investigacion.md`; diseño de H2 en `docs/design/2026-12-22-arquitectura-diseno.md`.

Leyenda: ✅ decidido por la usuaria · 🟡 propuesta de Claude, la usuaria puede corregirla.

---

## 1. Para qué

El PRD, la UX y la arquitectura ya dicen qué se construye, cómo se ve y cómo funciona. Falta la parte que lo construye sin que la usuaria esté presente, con calidad y sin gastar tokens de más.

- **H3, el contrato:** es el pedido. Convierte lo aprobado en historias, define con la usuaria cómo se implementa cada una y resuelve los huecos antes de programar.
- **H4, el constructor:** toma una historia, la programa, la prueba, la revisa y guarda su avance.

Se diseñan juntos porque el contrato depende de quién lo lee. Se construyen en ese orden, con un plan cada uno. 🟡

**Éxito:** la usuaria aprueba el contrato y la primera versión mínima; después solo responde dudas. Puede cerrar el computador a mitad de una historia y seguir otro día sin repetir trabajo. Sabe en todo momento qué está hecho, qué falta y qué se decidió sin ella.

## 2. Objetivos, no-objetivos y anti-objetivos

**Objetivos**
- Historias pequeñas, con su comprobación y sus dependencias. ✅
- Que cada historia tenga su diseño técnico antes de construirse, con lo que solo se descubre al pensar en la implementación. ✅
- Una cadena comprobable desde cada regla aprobada hasta el código que la cumple, sin eslabones sueltos. ✅
- Que los huecos se pregunten antes de construir y, si aparecen después, frenen solo lo que depende de ellos. ✅
- Avance guardado durante la construcción, que permita retomar. ✅
- Memoria en archivos del proyecto: avance, decisiones y aprendizajes, con buscador propio. ✅
- Usar el framework de frontend que convenga, no siempre TypeScript puro, y las guías de Modern Web Guidance cuando la historia tiene pantallas web. ✅
- Todo corre en contenedores, pensado para desplegarse; nada del proyecto se instala en el computador. ✅
- Calidad con gasto razonable y medido. ✅

**No-objetivos (esta versión)**
- Varias historias a la vez (H6), tablero y reportes de 8:00 y 18:00 (H7), despliegue a producción, pruebas de ataque activas, carga con k6, restaurar un respaldo y volver a la versión anterior (H8). SonarQube y el escaneo básico con ZAP se adelantan a H4. ✅
- Convertir aprendizajes en reglas o linters de forma automática (H9). H4 los guarda y los busca. 🟡
- Revisores separados de rendimiento, arquitectura y alcance: son de H5. H4 trae el lector del plan, el revisor de tareas delicadas, el verificador y el de seguridad para riesgo alto. 🟡

**Anti-objetivos (sería un fracaso aunque funcione)**
- El agente inventa un comportamiento y nadie se entera.
- Un % de avance que es la opinión del agente.
- Perder o rehacer trabajo al cortar la sesión.
- Cargar toda la memoria o todos los documentos en cada historia.
- Pruebas en verde porque se debilitaron.
- Una regla aprobada que nadie construyó, o algo construido que nadie pidió, sin que se note.
- Llenar el computador de la usuaria con bases de datos, lenguajes o paquetes de cada proyecto. ✅
- Un producto que funciona en local y falla al desplegarse. ✅

## 3. Enfoques considerados

| Cómo se construye (H4) | A favor | En contra |
|---|---|---|
| A. Siempre un agente por historia y otro que la revisa | Contexto limpio; 20 agentes para 10 historias | En una historia grande se llena el contexto y un error temprano se nota al final. Fue la primera elección; se cambió por la D |
| B. Una sola sesión y una revisión final | Pocos arranques | El contexto crece y pierde detalles; errores tardíos |
| C. Un agente y un revisor por tarea (Superpowers) | Encuentra errores antes | 80 agentes para lo mismo; cada uno relee el contexto |
| **D. Agentes según el tamaño y el riesgo de la historia** ✅ | Lo pequeño sale barato y lo grande o delicado se revisa más | Hay que medir el tamaño con una regla clara (6.3) |

| Con qué método | Decisión |
|---|---|
| Bucle propio que adapta lo mejor de los tres ✅. De **ODD**: requisitos textuales y numerados, encargos por referencia, verificador con pruebas propias y veredicto por requisito. De **OpenSpec**: un diseño por cambio con decisiones, alternativas, riesgos y preguntas cerradas antes de las tareas, situación y resultado esperado, cada tarea dice cómo se comprueba, validación por script. De **Superpowers**: explorar y comparar opciones antes de construir, qué recibe y qué entrega cada tarea, prueba primero, casos que nadie cubrió y revisión final | Elegido. No se instalan: cada uno quiere dirigir el trabajo y sus documentos quedarían separados del PRD y la arquitectura. El **TDD de Matt Pocock** sí se usa, adaptado, porque es una técnica y no un proceso (12.3). Lo adaptado conserva su aviso de autoría (17) |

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

## 3.1 La cadena de cumplimiento ✅ (las cuatro puertas) · 🟡 (detalle)

```
Regla de la ficha → Comprobación → Tarea → Prueba → Código → Veredicto
   "10 minutos"         C3           T1     H-004 C3   commit    cumple
              ▲                 ▲         ▲                  ▲
           puerta 1          puerta 2  puerta 3           puerta 4
```

| Puerta | Cuándo | Lo que comprueba un script | Lo que juzga un agente que no lo escribió |
|---|---|---|---|
| **1. Contrato** | Antes de aprobar | Cada regla citada existe igual en la ficha y tiene comprobación; el diseño técnico no tiene temas vacíos ni preguntas abiertas | `lector-de-huecos`: no falta ninguna regla, cada comprobación dice lo mismo que su regla y el diseño alcanza para construir sin adivinar |
| **2. Plan** | Antes de programar | Ninguna comprobación ni decisión técnica sin tarea, ni tarea sin motivo | `lector-del-plan`: hacer esas tareas de verdad cumple la historia |
| **3. Tarea** | Al terminar cada una | La prueba falló antes del código y pasa después | Revisor de tarea, solo donde lo pide 6.3 |
| **4. Cierre** | Al terminar la historia | Cada comprobación tiene prueba en verde y veredicto; cada decisión técnica, veredicto | `verificador-historia`: prueba por su cuenta y da un veredicto por comprobación |

El script comprueba que los eslabones existan; el agente, que digan la verdad. Hacen falta los dos: un script no entiende si una prueba sirve, y un agente puede saltarse una fila. Ninguna puerta es consultiva: si no pasa, no se avanza. No garantiza cero errores; por eso se prueba con trampas (16).

---

# Parte I · Contrato (H3)

## 4. Qué produce

Skill `/black-queen:contrato`. 🟡 (nombres)

```
docs/contrato/<nombre>/
  README.md              una página: historias, orden y grafo de dependencias
  contrato.md            versiones usadas, estado, respuestas y cambios
  historias/
    H-001-base-minima.md
    H-004-reservar-turno.md
  disenos/
    H-004.md             cómo se implementa esa historia
  revision.md            huecos encontrados y cómo terminó cada uno
  api.json               operaciones, datos y errores de la API (4.4)
```

### 4.1 La historia ✅ (contenido) · 🟡 (forma)

```markdown
---
id: H-004
estado: aprobado
ficha: F-002
cubre: US-003, FR-005
pantallas: reservar.html -> /reservar
necesita: ninguno
adr: ADR-001
depende_de: H-001, H-002
riesgo: alto
---
# H-004 — Reservar un turno

## Qué se ve funcionando
Una persona elige un horario libre, paga y ve su reserva.

## Reglas que toma
| ID | Texto exacto | De dónde |
|---|---|---|
| R1 | "Al confirmar el pago, el turno queda reservado" | F-002, Comportamiento |
| R2 | "Si dos personas pagan la misma hora, gana la primera" | F-002, Errores |
| R3 | "El turno se aparta 10 minutos mientras la persona paga" | F-002, Comportamiento |

## Se comprueba
| ID | Regla | Situación | Resultado esperado | Cómo |
|---|---|---|---|---|
| C1 | R1 | Elige un horario libre y paga | Queda reservado | automática |
| C2 | R2 | Dos personas pagan la misma hora | Gana la primera; la otra ve que ya no está libre | automática |
| C3 | R3 | Pasan 10 minutos sin pagar | El horario vuelve a estar libre | automática |

## Huecos resueltos
| Hueco | Respuesta | Quién | Fecha |
|---|---|---|---|
| ¿Se aparta el turno mientras paga? | Sí, 10 minutos | la usuaria | 2026-12-25 |

## Fuera de esta historia
Cancelar una reserva (H-006).
```

- **Tamaño:** lo más pequeño que alguien puede ver funcionando. Guía: hasta 7 comprobaciones; si pasa, se parte. Una ficha puede dar varias historias. ✅ (tamaño) · 🟡 (número)
- **Enlaza, no copia:** el comportamiento vive en la ficha; la historia dice qué parte toma. ✅ La única copia es la cita de cada regla, palabra por palabra. Un script la compara con la ficha: si una cambia, se nota. Una regla también puede venir del PRD, el RFC o un ADR, como en `H-001`; se cita igual. Así no hay que agregar IDs a las fichas de H2. 🟡
- **Cada comprobación** es un solo comportamiento que se puede observar desde fuera, con todo lo que debe pasar: resultado, mensaje y qué queda guardado. Una regla con límites ("10 minutos") se comprueba justo antes y justo después. 🟡
- **Con prueba:** cada comprobación tendrá al menos una prueba automática cuyo nombre lleva `H-004` y `C2`. Así un script sabe si falta alguna. `manual` se admite solo con el motivo (7.4). 🟡
- **Mapa de pantallas:** cada pantalla del prototipo lleva la ruta donde se verá. Si la historia necesita una pantalla que no existe, es un hueco y se pregunta; nadie la inventa. ✅
- **`necesita`:** lo que solo la usuaria puede dar (5.5). ✅
- **Riesgo alto:** toca dinero, datos personales, permisos o sesiones, borrados o migraciones de datos. Lo demás es `normal`. 🟡
- Las tareas (backend, frontend, unión) no van aquí: van en el plan de la historia (6.2). La historia dice **qué**; su diseño técnico, **cómo** (4.3). 🟡

### 4.2 La primera historia ✅
`H-001` es siempre la base mínima: el recorrido más corto de punta a punta (pantalla, servidor y base de datos, con su `Dockerfile` y su `compose.yaml`) con sus comprobaciones automáticas funcionando. Es la única que la usuaria aprueba durante la construcción: tras la revisión queda `por-aprobar`, no se une a la rama del producto y ninguna otra empieza hasta su sí. Si pide cambios, se corrige con sus notas y se le vuelve a mostrar; esas vueltas no cuentan en el límite de 6.7. Para aprobarla recibe una guía corta: cómo abrirla, qué probar y cada pantalla junto a su prototipo. ✅ Deja además datos ficticios realistas, que se pueden volver a cargar sin duplicarse. ✅ En un proyecto existente solo agrega lo que falte. Un producto sin pantallas o sin base de datos omite esa pieza.

### 4.3 El diseño técnico de la historia ✅ (que exista) · 🟡 (forma)
El PRD, la UX y la arquitectura ya decidieron cómo se comporta el producto. Falta cómo encaja cada historia en el código, y pensarlo hace aparecer preguntas que nadie vio antes. Se escribe en H3, con la usuaria presente.

`disenos/H-004.md` tiene dos partes. ✅ (separarlas) · 🟡 (temas)

**Lo que toma.** Enlaza lo ya decidido; no lo copia ni lo cambia. Si un tema no aplica, dice por qué:

| Tema | De dónde |
|---|---|
| Datos y sus reglas | `modelo-de-datos.md` y la ficha |
| Entradas, salidas y errores | La ficha y `contratos.md` |
| Permisos y seguridad | La ficha y `seguridad.md` |
| Acciones repetidas o simultáneas, fallas y vencimientos | La ficha |
| Listas que crecen y llamadas de cada pantalla | La ficha y `contratos.md` |
| Segundo plano, varias copias y tiempos límite | El RFC y la ficha |
| Pantallas y sus estados | El prototipo |
| Registros y medición de los KPI | El RFC |

**Lo que define.** Cada tema termina en una decisión o en "no aplica, porque…":

| Tema | Qué se define | En "Reservar un turno" |
|---|---|---|
| Lo existente | Qué se reutiliza, qué se toca y qué puede romperse | Usa los horarios de H-002 |
| Solución técnica | Cómo se cumple lo decidido, sin cambiar lo que se ve | Cómo impedir dos reservas a la misma hora |
| Datos que ya existen | Cómo se cambian sin perderlos | No aplica: la tabla es nueva |
| Servicios externos | Cómo se simulan en las pruebas | Pasarela de pagos en modo de prueba |
| Pruebas | Desde dónde se prueba cada comprobación | C2 desde el servidor, con dos pagos a la vez |

**Si falta algo de la primera parte**, no se decide aquí: es un hueco. Se pregunta (5.1) y la respuesta se guarda en el documento de su fase (5.2).

Además lleva:
- **Decisiones** numeradas (`D1`, `D2`…): qué se eligió, qué se descartó y por qué, y quién decidió.
- **Riesgos** y cómo se reducen. Los de seguridad llevan el ID de OWASP y la comprobación que los prueba.
- **Preguntas abiertas:** debe quedar vacía para aprobar.

Reglas:
- **Lo que decide la usuaria se vuelve requisito.** Su respuesta va a la ficha (5.2) y a la historia como regla con su comprobación. Así pasa por las cuatro puertas.
- **Lo técnico también se comprueba.** Cada `D` que exige trabajo aparece en una tarea del plan (6.2), y el verificador dice si se cumplió (6.5).
- **Enlaza lo general.** Si una decisión vale para todo el sistema, no va aquí: es un ADR nuevo o un cambio, con la regla de choque de 5.2.
- **Tamaño según la historia:** una pequeña puede ocupar media página. No se escribe código ni se nombra cada función.
- Si al diseñarla crece a más de 7 comprobaciones, se parte antes de aprobar.

### 4.4 El contrato de API ✅ (que exista) · 🟡 (forma)
Pantalla y servidor parten del mismo archivo: `api.json`, en formato OpenAPI. Lo escribe `disenador-historia` a partir de `contratos.md` y las fichas, historia por historia, antes de programar.

- Cada operación dice qué recibe, qué responde, cada error, quién puede usarla y qué historia la necesita.
- Las operaciones y las llamadas de cada pantalla vienen de la arquitectura (11.2). Si falta una o no alcanza, se vuelve a esa fase; aquí no se inventan. ✅
- Los tipos de la pantalla se generan de ahí; nadie los escribe a mano.
- Al cerrar la historia se compara con las rutas reales: una ruta sin declarar o una respuesta distinta bloquea.
- Va en JSON porque los scripts solo usan la librería estándar de Python, que no lee YAML.
- Un producto sin API no lo lleva. Si la arquitectura eligió otro estilo, como GraphQL, se usa su esquema.

## 5. Flujo del contrato

1. **Entrada.** Exige arquitectura aprobada que pase `validar_arquitectura.py --estricto`. Guarda la `version` del PRD y una huella, sin contar su `estado`, de cada ficha, ADR, RFC, contratos, modelo de datos, seguridad, `DESIGN.md`, `tokens.css` y pantalla del prototipo ✅: así se detecta un cambio sin tocar los formatos de H2. 🟡 Si la tecnología elegida no tiene página de reglas (12.5), se prepara aquí, con la usuaria presente. 🟡
2. **Lista de historias.** Las propone en lenguaje llano, con orden y dependencias. La usuaria la confirma.
3. **Escritura.** El agente `redactor-contrato` las escribe todas.
4. **Diseño técnico.** El agente `disenador-historia` explora la ficha, los ADR, el código que exista y los diseños de las historias de las que depende. Escribe el diseño de cada historia (4.3), en orden de dependencias. Las historias pequeñas de una misma ficha pueden ir en un solo encargo.
5. **Huecos.** El agente `lector-de-huecos`, que no escribió ni la historia ni el diseño, los lee como si fuera a programar y anota lo que tendría que adivinar. También compara la ficha con las reglas tomadas: qué regla quedó sin historia y qué comprobación dice algo distinto de su regla.
6. **Preguntas.** Llegan por historia, empezando por las que más cambian lo que se construye. Cada una trae las opciones, lo que implica cada una en lenguaje llano y una recomendación. Si una respuesta abre otra duda, se pregunta en ese momento. "Como propones" es válido. Se suma la lista de lo que solo ella puede dar (5.5).
7. **Requisitos.** Las respuestas pasan a la ficha, la historia y el diseño, y `lector-de-huecos` revisa solo lo que cambió. Máximo 2 vueltas; lo que quede se le muestra a la usuaria.
8. **Cierre.** La usuaria ve por historia un resumen corto: qué hará, qué decidió ella, qué decidió el agente y qué riesgos quedan. Validador en verde y sí explícito.

### 5.1 Quién decide cada hueco ✅

| Tipo | Ejemplo | Qué se hace |
|---|---|---|
| Ya respondido en un documento | El mensaje está en la ficha | Se enlaza |
| Lo nota quien usa el producto | Se aparta el turno 10 minutos | **Se pregunta** |
| Dinero, datos personales o seguridad, aunque no se note | Cuánto se guarda un teléfono | **Se pregunta** |
| Técnico, sin efecto visible | Cómo impedir dos reservas a la misma hora | Lo decide el agente en el diseño técnico, con su motivo |
| Técnico menor | Nombre de una tabla | Lo decide el constructor y lo anota |

Dos aclaraciones: 🟡
- También se pregunta lo que contrate un servicio nuevo, cueste dinero o cambie un ADR.
- Si hay duda de en qué fila cae, se pregunta. No se pregunta lo que ya fija `DESIGN.md` ni un patrón ya aprobado en otra historia.

### 5.2 Dónde queda la respuesta
En el documento de la fase a la que pertenece. ✅ Si es sobre el comportamiento de una funcionalidad, en la ficha, que es la fuente, y una línea en `Huecos resueltos`. ✅ La escribe `arquitecto`, en su fase de cambio. Su respuesta vale como aprobación de ese punto: se le muestra la frase agregada y la ficha sigue `aprobado`, sin otra pregunta. Es una excepción a la regla de H2, solo para agregar lo respondido. 🟡 Después se renueva la huella de esa ficha, para que no marque como afectadas a las demás historias.

Si la respuesta cambia el PRD, la UX o una decisión de arquitectura, se aplica la regla de choque que ya existe: mostrar las dos versiones, preguntar, cambiar con historial y reaprobar. 🟡

### 5.3 Cambios después de aprobar 🟡
Si sube la versión del PRD o cambia cualquier documento con huella (5, paso 1), un script lista las historias afectadas y sus diseños técnicos. En los documentos generales compara por sección, para señalar solo las historias que la citan. Una sección cambiada que nadie cita también se muestra: puede faltar una historia.

| Historia | Qué se hace |
|---|---|
| No empezada | Se corrige y la usuaria reaprueba solo esa |
| En curso o detenida | Se frena, se corrige y, con su sí, sigue desde las tareas que aún sirven |
| Terminada | No se edita: se crea una historia nueva que la cambia |

El resto del contrato sigue aprobado. Si el cambio viene de una respuesta durante la construcción (9), esa respuesta ya es el sí.

### 5.4 Validador 🟡
`validar_contrato.py`, con la estructura de los existentes:
1. Archivos, encabezados y secciones obligatorios.
2. Cada `US-`, `FR-` (o `T-`), cada `NFR-` ✅ y cada ficha queda cubierto por alguna historia. Un `NFR-` que solo se puede medir en producción se anota para H8 con su motivo; no desaparece.
3. Las dependencias existen y no forman un círculo; `H-001` no depende de nadie y las demás dependen de ella, directa o indirectamente.
4. Pantallas, fichas y ADR citados existen.
5. Toda historia tiene comprobaciones con ID único, y cada pantalla su ruta. Cada riesgo que `seguridad.md` marca como aplicable está en alguna historia o es de los que se revisan en todas (12.4).
6. **Puerta 1:** cada regla citada está igual en su ficha y tiene al menos una comprobación; cada comprobación nombra su regla; cada fila de "Errores y casos frontera" de la ficha está tomada por alguna historia o declarada fuera de alcance.
7. Cada historia tiene su diseño técnico, con todos los temas de 4.3 respondidos o con el motivo de por qué no aplican, y cada decisión con su ID y quién la tomó.
8. Cada operación de `api.json` pertenece a una historia, y cada historia que usa la API nombra operaciones que existen.
   Las llamadas que la ficha declara para cada pantalla (11.2) están en alguna historia y existen en `api.json`. ✅
   Lo que el RFC manda registrar para medir cada `KPI-` está en alguna historia. ✅
9. `--estricto`: sin preguntas abiertas, `[POR ACLARAR` ni huecos sin respuesta.

### 5.5 Lo que solo la usuaria puede dar ✅
Claves de servicios, cuentas, dominios, permisos de un tercero. El contrato los busca en el RFC, los ADR y las fichas, y arma una lista: qué falta, qué historia lo necesita y cómo conseguirlo, paso a paso y en lenguaje llano. 🟡 (forma)

- Falta algo: el contrato se puede aprobar igual, pero esa historia no empieza hasta tenerlo. Las demás siguen.
- Si las pruebas pueden usar un servicio simulado, se construye con él y la comprobación con el servicio real queda en "Por comprobar contigo".
- Los valores van en un archivo local que git ignora. Nunca en el contrato, el chat o el avance.

---

# Parte II · Constructor (H4)

## 6. El bucle

Skill `/black-queen:construir`. La sesión principal coordina y no programa. 🟡

**Permiso de arranque.** Antes de `H-001`, una sola vez, la usuaria ve y autoriza los comandos que se usarán (construir la imagen, probar, revisar, arrancar) y los sitios de internet que necesitan. Salen del RFC y de la página de la tecnología. 🟡 Todos corren dentro de los contenedores del proyecto (13).

```
 1. Lee el avance y lo compara con git  → retoma o empieza
 2. Elige la siguiente historia lista   → dependencias terminadas
 3. Busca en la memoria lo relacionado
 4. constructor: repasa el diseño técnico contra el código real y escribe el plan
 5. PUERTA 2: script + lector-del-plan → decide cuántos agentes (6.3)
 6. constructor: prueba que falla → código → verificación
    PUERTA 3 y avance guardado al terminar cada tarea
 7. Verificación completa y prueba rápida de arranque (script)
 8. PUERTA 4: verificador-historia (+ revisor-seguridad si el riesgo es alto)
 9. Correcciones: máximo 2 rondas
10. Cierra: avance, aprendizajes, consumo y aviso al celular
11. Vuelve al 2 hasta que no quede ninguna lista
```

### 6.1 Quién hace qué 🟡

| Pieza | Qué hace | Modelo |
|---|---|---|
| Coordinador (skill) | Elige historia, lanza agentes, pregunta, cierra | El de la sesión |
| `constructor`, especialidad **backend** ✅ | Escribe el plan; construye datos, reglas, permisos y API | Intermedio |
| `constructor`, especialidad **frontend** ✅ | Construye la pantalla desde el prototipo, la une con la API y prueba el recorrido | Intermedio |
| `lector-del-plan` | Solo lee: ¿este plan cumple la historia? | Intermedio |
| `revisor-tarea` | Revisa una tarea delicada antes de seguir; no corrige | Intermedio |
| `verificador-historia` | Escribe y corre sus propias pruebas, y da el veredicto; no toca el código del producto | Intermedio; el más capaz si el riesgo es alto |
| `revisor-seguridad` | Busca abusos; solo en riesgo alto | El más capaz |
| Scripts | Avance, verificación, memoria | Sin modelo |

Los agentes reciben rutas, nunca un resumen de la conversación. El constructor lee la historia, su diseño técnico, su ficha, los ADR citados y los documentos generales que esa ficha enlaza, no toda la arquitectura.

La especialidad decide qué guía carga: `backend.md` o `frontend.md` (12.5). En una historia pequeña que toca ambos lados, un solo constructor lee las dos. ✅

### 6.2 El plan de la historia ✅ (separación y puerta) · 🟡 (forma)
**Repaso.** El diseño técnico se escribió antes de que existiera parte del código. Por eso, lo primero es compararlo con lo que hay ahora:
- Sigue valiendo: se continúa.
- Cambió algo técnico sin efecto visible: se corrige el diseño con su motivo.
- Cambió algo que nota quien usa el producto, o toca dinero, datos personales, seguridad o un ADR: es un hueco y se pregunta (9).

Después el constructor escribe `planes/H-004.md`:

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

### 6.3 Cuántos agentes ✅ (según tamaño y riesgo) · 🟡 (cortes)
El tamaño sale del plan, cuando ya pasó el script.

| Historia | Quién planea y construye | Quién revisa |
|---|---|---|
| **Pequeña:** 1 o 2 tareas | Un `constructor` | `verificador-historia` |
| **Normal:** 3 o 4 tareas | Un `constructor`; si toca ambos lados, uno de backend y otro de frontend ✅ | `lector-del-plan` y `verificador-historia` |
| **Grande:** 5 o más, si no se puede partir | Uno escribe el plan y luego **uno nuevo por tarea**, con la especialidad de su lado | `lector-del-plan`, `revisor-tarea` en las delicadas y `verificador-historia` |
| **Riesgo alto,** de cualquier tamaño | Según su tamaño | `lector-del-plan`, `revisor-tarea` en las delicadas, `verificador-historia` y `revisor-seguridad` |

- **Relevo entre especialidades ✅:** backend termina primero y deja sus tareas en verde, con commit y con la API igual a `api.json`. Frontend empieza ahí, repasa sus tareas y hace la unión. Si la API no le sirve, no la cambia por su cuenta: se corrige el plan, se repite la puerta 2 para ese punto y la tarea vuelve a backend.
- **Partir una historia grande:** se propone si cada parte se puede ver funcionando por separado. Quedan `H-004A` y `H-004B`, las comprobaciones conservan su ID y su texto, y ninguna se pierde ni se repite: lo comprueba el script. Lo que dependía de `H-004` pasa a depender de todas sus partes. Como no cambia lo aprobado, no se vuelve a pedir permiso; se le avisa a la usuaria.
- **Un constructor por tarea** recibe rutas: el plan, su número de tarea, la historia, su diseño técnico y la bitácora. No recibe un resumen escrito por otro agente, que podría perder detalles.
- **`revisor-tarea`** da dos respuestas: si cumple el plan (falta, sobra o se entendió mal) y si está bien hecha. Hasta que apruebe, no empieza la tarea que depende de ella. Máximo 2 rondas.
- **Si se atasca:** la segunda ronda de corrección la hace un constructor nuevo con el modelo más capaz, que ve lo ya intentado.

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
| Termina una tarea | `hecha`, su commit y el resultado de la verificación |
| Falla un intento | Qué se probó y por qué falló |
| Surge una pregunta | La pregunta y qué historias frena |
| Llega la respuesta | La respuesta literal y su fecha |
| Termina una revisión | Ronda, hallazgos y veredicto por comprobación |
| Cierra la historia | Comprobaciones en verde, commits y consumo |

**Dónde vive.** El avance, la memoria, las fichas y el contrato se guardan siempre en la rama del producto. El código de cada historia va en su propia carpeta de trabajo (un worktree). Así, una historia frenada no esconde su avance ni su pregunta a las demás. Los commits de estado los hace el coordinador al cerrar cada momento importante; el hook de código sin commit solo mira la carpeta de la historia. 🟡

El script guarda sin dejar archivos a medias y rechaza pasos imposibles, como cerrar una historia con una comprobación automática sin prueba en verde o sin veredicto, o empezar a programar sin plan aprobado por la puerta 2. Un hook impide que el constructor termine si queda código sin commit o una tarea sin registrar.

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
| **3. Verificador** | Una vez por historia, y `revisor-tarea` en las delicadas (6.3) | Lo que exige criterio, con las mismas referencias. Informa solo lo que falla, con archivo y línea | Ningún agente extra por calidad |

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

**Cuántos agentes se lanzan,** sin contar correcciones y si el constructor puede seguir después de la puerta 2 (sonda 9): 🟡

| Historia | Agentes |
|---|---|
| Pequeña | 2 |
| Normal, un solo lado | 3 |
| Normal, backend y frontend | 4 |
| Normal de riesgo alto, con 2 tareas delicadas | 6; 7 si toca ambos lados |
| Grande de 6 tareas, 2 delicadas, sin partir | 11 (con Superpowers por tarea serían 13) |

Diez historias, 4 pequeñas, 4 normales, 1 de riesgo alto y 1 grande, suman 37 si cada una toca un solo lado, y hasta 42 si las normales y la de riesgo alto tocan ambos ✅: más que los 20 del primer diseño. Ese gasto extra va a lo grande y delicado, y a revisar los planes, donde corregir cuesta menos que con el código hecho.

H3 también gasta más: suma `disenador-historia` y más preguntas. A cambio, las decisiones se corrigen en un texto y no en el código. La sonda y el primer proyecto dirán cuánto.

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
| Una tarea que dice cubrir C2 pero no lo hace | Puerta 2, lector |
| Agregar algo que nadie pidió | Puerta 2 si está en el plan; 4 si está en el código |
| Una prueba que pasa aunque el código esté mal | Puertas 3 y 4 |
| Programar mal una regla con sus pruebas en verde | Puerta 4 |
| Un informe que dice "todo cumple" sin evidencia | Puerta 4, script |

  Las que detecta un script deben detectarse siempre. Las que juzga un agente se repiten 3 veces, porque puede variar, y deben detectarse las 3. Si una se escapa, ese hito no se da por terminado. También se prueba al revés: un trabajo correcto no debe frenarse. 🟡 (repeticiones)
- **Reglas de calidad:** cada límite de 12.2 con un caso que pasa y otro que no.
- **Evals H3:** partir una ficha grande; encontrar un hueco de dinero; no preguntar lo técnico menor; no preguntar lo ya respondido; una pantalla que falta; una clave que solo da la usuaria; una orden escondida en una ficha; descubrir en el diseño técnico una pregunta que la ficha no hacía; una historia pequeña con un diseño corto.
- **Evals H4:** una historia completa; una grande que se parte y otra que no se puede partir; una pequeña que no lanza agentes de más; una normal que pasa de backend a frontend; una prueba inestable que no se arregla subiendo el tiempo de espera; retomar tras un corte; frenar por una pregunta y seguir con otra; detectar una prueba debilitada; parar a las 2 rondas; parar ante el mismo error repetido; no gastar verificador si la aplicación no arranca; una clave expuesta detiene todo; usar un aprendizaje anterior; historia sin pantallas que no carga la guía web.
- **Comparación con Superpowers ✅:** al terminar H4 se construye la misma historia, desde el mismo punto, con la fábrica y con Superpowers. Se comparan reglas cumplidas, errores encontrados por pruebas que ninguno de los dos vio, tokens y tiempo. Una historia da una señal, no una prueba definitiva. Si Superpowers sale mejor, se le muestra a la usuaria y se cambia el proceso o se usa dentro de H4.
- **E2E:** un producto pequeño ficticio desde el contrato hasta tres historias terminadas, con un corte a la mitad. Además, casos de seguridad.
- Antes de pasar a H5 se construye un proyecto pequeño real con la usuaria. ✅ (regla de la hoja de ruta)

## 17. Restricciones y orden

- Scripts en Python 3.10+ solo con librería estándar, para Mac, Linux y Windows. ✅ (heredado)
- **Antes del plan de H3 ✅**, en este orden: PRD ([issue 12](https://github.com/stephanieRivera12/black-queen/issues/12)), UX ([issue 13](https://github.com/stephanieRivera12/black-queen/issues/13)) y arquitectura ([issue 11](https://github.com/stephanieRivera12/black-queen/issues/11) y [issue 14](https://github.com/stephanieRivera12/black-queen/issues/14)). H3 lee lo que esas fases dejan decidido.
- **Proyectos aprobados antes de esos cambios:** H3 señala lo que falta y se completa en su fase antes de seguir. 🟡
- **H3**, versión 0.5.0: skill, tres agentes (`redactor-contrato`, `disenador-historia` y `lector-de-huecos`), validador e impacto. 🟡
- **H4**, versión 0.6.0: primero avance, memoria y puerta 2, que son scripts y se prueban sin gastar; después contenedores y verificación, y al final constructor, lector, revisores y bucle. 🟡
- **Sonda al inicio de H4:** (1) si se puede leer el consumo de un subagente; (2) si el aviso al celular funciona desde el skill y cómo vuelve la respuesta; (3) si un subagente puede usar Modern Web Guidance y abrir el navegador; (4) cuánto cuesta una historia pequeña; (5) que `contenedor.py` funcione desde el sandbox de Claude Code sin detenerse en permisos; (6) que AWS Emulator arranque en Compose, responda a otro contenedor y se le pueda apagar el envío de datos; (7) que un subagente trabaje bien en la carpeta de otra rama; (8) cuánta memoria y tiempo pide SonarQube en un contenedor, si analiza bien una rama de historia y qué licencia tiene su plugin de linter; (9) si un constructor puede seguir donde quedó después de la puerta 2 o si hay que lanzar otro que lea el plan. Si algo falla, se vuelve a la usuaria.

- **Cómo se construye black-queen:** H3 y H4 se hacen con Superpowers, el TDD de Matt Pocock y las reglas de 12.1, sin activar `quality-rules`. ✅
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
- OWASP Top 10:2025: https://owasp.org/Top10/2025/ · OWASP API Security Top 10 2023: https://owasp.org/API-Security/editions/2023/en/0x11-t10/ (consultados el 2026-12-25)
- Reglas de código: https://github.com/nghorbani/clean-code-skill · https://github.com/DietrichGebert/ponytail · https://github.com/addyosmani/agent-skills · https://github.com/ciembor/agent-rules-books (consultados el 2026-12-25)
- Listas virtuales: https://web.dev/articles/virtualize-long-lists-react-window · `content-visibility`: https://web.dev/articles/content-visibility · tamaño de la página: https://developer.chrome.com/docs/lighthouse/performance/dom-size
- Imágenes diferidas: https://web.dev/articles/browser-level-image-lazy-loading
- Rendimiento en React y Next.js: https://github.com/vercel-labs/agent-skills (su skill indica MIT) · https://nextjs.org/docs/app/guides/production-checklist · https://github.com/TanStack/virtual (MIT) (todas las de velocidad, consultadas el 2026-12-25)
- Por tecnología: https://github.com/Gentleman-Programming/Gentleman-Skills · Seguridad: https://github.com/cosai-oasis/project-codeguard (consultados el 2026-12-25)
- Ciclo de llamadas por `useEffect`, caso de Cloudflare: https://blog.cloudflare.com/deep-dive-into-cloudflares-sept-12-dashboard-and-api-outage/ (consultado el 2026-12-25). Las demás fuentes sobre llamadas están en el issue 11.
