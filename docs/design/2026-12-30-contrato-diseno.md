# black-queen — Diseño del contrato (H3)

Fecha: 2026-12-30
Estado: **aprobado por la usuaria el 2026-12-30.** Nada construido.
Reemplaza, junto con `2026-12-30-constructor-diseno.md` (H4), al diseño conjunto `2026-12-25-construccion-diseno.md`. La numeración se conserva: las secciones 1 a 5 están aquí y de la 6 en adelante en H4.
Comparación con otras herramientas: `2026-12-30-benchmark-diseno.md`.

Leyenda: ✅ decidido por la usuaria · 🟡 propuesta de Claude, la usuaria puede corregirla.

**Qué cambia frente al diseño del 25 de diciembre**
- H3 y H4 van en documentos separados. ✅
- Un cambio se puede pedir en una conversación, y la fábrica llama a UX o a arquitectura solo para la parte que falte (5.6). ✅
- Cada regla dice si agrega, cambia o quita (4.1). ✅

---

## 1. Para qué

El PRD, la UX y la arquitectura ya dicen qué se construye, cómo se ve y cómo funciona. El contrato lo convierte en historias listas para programar, define con la usuaria cómo se implementa cada una y resuelve los huecos antes de escribir código.

**Éxito:** quien programa no tiene que adivinar nada. La usuaria aprueba una vez y después solo responde dudas nuevas. Y si el producto ya existe, puede pedir un cambio conversando, sin rehacer lo aprobado.

## 2. Objetivos, no-objetivos y anti-objetivos

**Objetivos**
- Historias pequeñas, con su comprobación y sus dependencias. ✅
- Que cada historia tenga su diseño técnico antes de construirse. ✅
- Una cadena comprobable desde cada regla aprobada hasta el código que la cumple. ✅
- Que los huecos se pregunten antes de construir. ✅
- Que se pueda empezar desde una conversación en un proyecto que ya existe. ✅

**No-objetivos**
- Escribir código, tareas o el plan de una historia: es de H4, porque depende del código que haya en ese momento. ✅
- Definir producto, pantallas o arquitectura: H3 lo recibe. Si falta, llama a la fase que le toca. ✅

**Anti-objetivos (sería un fracaso aunque funcione)**
- El agente inventa un comportamiento y nadie se entera.
- Una regla aprobada que ninguna historia toma, sin que se note.
- Repetir el PRD, la UX o la arquitectura completos por un cambio pequeño.
- Una conversación que salta una fase que sí hacía falta.

## 3. Enfoques considerados

| Con qué método | A favor | En contra |
|---|---|---|
| A. Instalar OpenSpec | Formato conocido; lleva bien los cambios sobre lo existente | Sus specs y diseños duplican fichas, historias y diseños técnicos; pide Node en el computador; no revisa cada tarea |
| B. Superpowers dentro de H4 | Ya está probado | Hay que adaptar su plan y su avance a las historias, y dependemos de sus cambios |
| **C. Bucle propio que adapta lo mejor de los dos** ✅ (2026-12-30) | Una sola fuente; la cadena no se corta | Hay que construirlo y probarlo |

De **OpenSpec** se toma: un diseño por cambio con decisiones, riesgos y preguntas cerradas, y marcar qué se agrega, cambia o quita. De **ODD**: requisitos textuales y numerados, y veredicto por requisito. De **Superpowers**, lo que toca a H4 (6.3).

| Cómo entra una conversación | A favor | En contra |
|---|---|---|
| Dentro de `/black-queen:contrato` | Un comando menos | Mezcla decidir qué falta con escribir historias |
| **Skill propia y corta, `/black-queen:cambio`** 🟡 | Se activa con "quiero agregar…"; solo conversa, reparte y termina en el contrato | Un comando más |
| Que la usuaria llame a cada fase | Nada que construir | Tiene que saber cuál le toca, que es lo que se quiere evitar |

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
| **3. Tarea** | Al terminar cada una | La prueba falló antes del código y pasa después | `revisor-tarea`: cumple el plan y está bien hecha; en **todas** las tareas ✅ |
| **4. Cierre** | Al terminar la historia | Cada comprobación tiene prueba en verde y veredicto; cada decisión técnica, veredicto | `verificador-historia`: prueba por su cuenta y da un veredicto por comprobación |

El script comprueba que los eslabones existan; el agente, que digan la verdad. Hacen falta los dos: un script no entiende si una prueba sirve, y un agente puede saltarse una fila. Ninguna puerta es consultiva: si no pasa, no se avanza. No garantiza cero errores; por eso se prueba con trampas (16).

H3 construye la puerta 1. Las otras tres son de H4.

---

# Contrato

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
| ID | Tipo | Texto exacto | De dónde |
|---|---|---|---|
| R1 | agrega | "Al confirmar el pago, el turno queda reservado" | F-002, Comportamiento |
| R2 | agrega | "Si dos personas pagan la misma hora, gana la primera" | F-002, Errores |
| R3 | agrega | "El turno se aparta 10 minutos mientras la persona paga" | F-002, Comportamiento |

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
- **Tipo de cada regla ✅ (idea de OpenSpec) · 🟡 (forma):** `agrega`, `cambia` o `quita`. Las dos últimas llevan además `## Qué cambia de lo construido`: la regla anterior, palabra por palabra, la historia y la comprobación que la probaban, y qué pasa con los datos que ya existen. La prueba anterior se reemplaza a propósito y con su motivo; así no parece una prueba debilitada (6.4). En un producto nuevo todas son `agrega`.
- **Cada comprobación** es un solo comportamiento que se puede observar desde fuera, con todo lo que debe pasar: resultado, mensaje y qué queda guardado. Una regla con límites ("10 minutos") se comprueba justo antes y justo después. 🟡
- **Con prueba:** cada comprobación tendrá al menos una prueba automática cuyo nombre lleva `H-004` y `C2`. Así un script sabe si falta alguna. `manual` se admite solo con el motivo (7.4). 🟡
- **Mapa de pantallas:** cada pantalla del prototipo lleva la ruta donde se verá. Si la historia necesita una pantalla que no existe, es un hueco y se pregunta; nadie la inventa. ✅
- **`necesita`:** lo que solo la usuaria puede dar (5.5). ✅
- **Riesgo alto:** toca dinero, datos personales, permisos o sesiones, borrados o migraciones de datos. Lo demás es `normal`. 🟡
- Las tareas (backend, frontend, unión) no van aquí: van en el plan de la historia (6.2). La historia dice **qué**; su diseño técnico, **cómo** (4.3). 🟡

### 4.2 La primera historia ✅
`H-001` es siempre la base mínima: el recorrido más corto de punta a punta (pantalla, servidor y base de datos, con su `Dockerfile` y su `compose.yaml`) con sus comprobaciones automáticas funcionando. Es la única que la usuaria aprueba durante la construcción: tras la revisión queda `por-aprobar`, no se une a la rama del producto y ninguna otra empieza hasta su sí. Si pide cambios, se corrige con sus notas y se le vuelve a mostrar; esas vueltas no cuentan en el límite de 6.7. Para aprobarla recibe una guía corta: cómo abrirla, qué probar y cada pantalla junto a su prototipo. ✅ Deja además datos ficticios realistas, que se pueden volver a cargar sin duplicarse. ✅ En un proyecto existente solo agrega lo que falte para poder construir y comprobar en contenedores; si no falta nada, no hay base mínima y la primera historia es ya la del cambio (5.6). Un producto sin pantallas o sin base de datos omite esa pieza.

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

1. **Entrada.** Dos caminos: el producto completo, o un cambio acordado en conversación (5.6). En los dos exige arquitectura aprobada que pase `validar_arquitectura.py --estricto`. Guarda la `version` del PRD y una huella, sin contar su `estado`, de cada ficha, ADR, RFC, contratos, modelo de datos, seguridad, `DESIGN.md`, `tokens.css` y pantalla del prototipo ✅: así se detecta un cambio sin tocar los formatos de H2. 🟡 Si la tecnología elegida no tiene página de reglas (12.5), se prepara aquí, con la usuaria presente. 🟡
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
3. Las dependencias existen y no forman un círculo; `H-001` no depende de nadie y las demás dependen de ella, directa o indirectamente. Si el proyecto ya tenía su base (4.2), `contrato.md` lo dice y no se exige.
4. Pantallas, fichas y ADR citados existen.
5. Toda historia tiene comprobaciones con ID único, y cada pantalla su ruta. Cada riesgo que `seguridad.md` marca como aplicable está en alguna historia o es de los que se revisan en todas (12.4).
6. **Puerta 1:** cada regla citada está igual en su ficha y tiene al menos una comprobación; cada comprobación nombra su regla; cada fila de "Errores y casos frontera" de la ficha está tomada por alguna historia o declarada fuera de alcance.
7. Cada historia tiene su diseño técnico, con todos los temas de 4.3 respondidos o con el motivo de por qué no aplican, y cada decisión con su ID y quién la tomó.
8. Cada operación de `api.json` pertenece a una historia, y cada historia que usa la API nombra operaciones que existen.
   Las llamadas que la ficha declara para cada pantalla (11.2) están en alguna historia y existen en `api.json`. ✅
   Lo que el RFC manda registrar para medir cada `KPI-` está en alguna historia. ✅
9. Cada regla `cambia` o `quita` nombra la regla, la historia y la comprobación anteriores, y existen; en un proyecto sin contrato previo, nombra el archivo donde se comporta así hoy.
10. `--estricto`: sin preguntas abiertas, `[POR ACLARAR` ni huecos sin respuesta.

### 5.5 Lo que solo la usuaria puede dar ✅
Claves de servicios, cuentas, dominios, permisos de un tercero. El contrato los busca en el RFC, los ADR y las fichas, y arma una lista: qué falta, qué historia lo necesita y cómo conseguirlo, paso a paso y en lenguaje llano. 🟡 (forma)

- Falta algo: el contrato se puede aprobar igual, pero esa historia no empieza hasta tenerlo. Las demás siguen.
- Si las pruebas pueden usar un servicio simulado, se construye con él y la comprobación con el servicio real queda en "Por comprobar contigo".
- Los valores van en un archivo local que git ignora. Nunca en el contrato, el chat o el avance.

### 5.6 Un cambio pedido en una conversación ✅ (que exista) · 🟡 (detalle)

Skill `/black-queen:cambio`. Sirve cuando el producto ya existe y la usuaria cuenta qué quiere: "que los clientes puedan cancelar su reserva".

```
Conversación → qué cambia exactamente → qué ya está decidido y qué falta
                                              │
        ┌───────────────┬─────────────────────┼──────────────────┐
   cambia el qué    falta una pantalla   falta una decisión   no falta nada
        ▼               ▼                técnica ▼                │
       PRD ──────────► UX ──────────► arquitectura ─────────────► contrato
   (solo esa parte)  (solo esa parte)  (solo esa parte)       (solo ese cambio)
```

1. **Lee antes de preguntar.** El PRD, la UX, la arquitectura, el contrato y el código que toca. No pregunta lo que ya está ahí.
2. **Conversa.** Una pregunta a la vez, en lenguaje llano, hasta entender qué cambia, para quién y por qué.
3. **Devuelve lo entendido:** qué se agrega, qué cambia y qué se quita, con el comportamiento de hoy al lado. La usuaria confirma.
4. **Muestra qué falta**, con el motivo, antes de llamar a nadie:

| Se necesita la fase si… | Y no, si… | Qué se llama |
|---|---|---|
| **PRD:** cambia lo que el producto permite, una regla o un límite aprobado | Ya está escrito y aprobado | "Cambio posterior a la aprobación" de `/black-queen:prd` |
| **UX:** hay una pantalla, un estado, un aviso o un recorrido que el prototipo no muestra | El prototipo ya lo muestra o no se ve nada nuevo | `/black-queen:ux`, solo esas pantallas y con el diseño actual |
| **Arquitectura:** hay datos, permisos, servicios, llamadas o una funcionalidad sin ficha, o choca con un ADR | La ficha y los ADR ya lo cubren | `/black-queen:arquitectura`, solo las fichas o decisiones afectadas |

5. **Llama en ese orden** y espera el sí de la usuaria en cada una. Una fase que no hace falta no se abre, y el motivo queda escrito.
6. **Sigue con el contrato** (paso 2 de la sección 5), solo con las historias del cambio. La puerta 1 y el sí final son los mismos.

**Según lo que exista**

| Situación | Qué hace |
|---|---|
| PRD, UX y arquitectura aprobados y suficientes | Va directo al contrato |
| Hay PRD, pero falta UX o arquitectura para esa parte | Llama solo a la que falta |
| Hay un documento sin aprobar | Lo retoma; no se construye sobre un borrador |
| Proyecto existente sin documentos de black-queen 🟡 | La conversación confirmada se guarda como pedido, con cada punto numerado `T-001`, `T-002`…, que UX y arquitectura ya aceptan. No se obliga a escribir el PRD de todo el producto; si el cambio es un producto entero, se propone hacerlo |
| Sin pantallas | Se confirma y se omite la UX |
| Solo hay que corregir un error 🟡 | Si lo aprobado ya dice cómo debía funcionar, pasa directo a una historia pequeña cuya primera comprobación reproduce el error |

**Reglas**
- El "sí" a la conversación no aprueba documentos: cada fase pide el suyo.
- Se guarda en `docs/cambios/CH-001-<nombre>/cambio.md`: pedido con sus palabras, qué agrega, cambia o quita, qué fases hicieron falta y por qué, y en cuál va. Con eso se retoma si se corta. 🟡
- Las historias nuevas siguen la numeración del contrato que ya exista y llevan `cambio: CH-001`.
- Si toca una historia en curso, se aplica 5.3.
- Un pedido con varios cambios que se pueden usar por separado se parte, y la usuaria elige el orden.
- **Cambio pequeño en las fases anteriores:** al terminar, UX y arquitectura deben volver a `cambio` en vez de ofrecer la fase siguiente. Las dos ya saben volver a quien las llamó en un caso; se amplía a este.

### 5.7 Pruebas de H3
- **Unitarias:** cada regla del validador; impacto de un cambio; reglas `cambia` y `quita` con y sin su origen; un proyecto con y sin base previa.
- **Trampas de la puerta 1:** quitar una regla de la ficha; escribir 15 minutos donde dice 10; un tema vacío o una pregunta abierta; un diseño que no dice qué pasa si el pago llega tarde; un `NFR-` que nadie toma; una regla `cambia` que no dice qué había antes. Las que detecta un script, siempre; las que juzga un agente, 3 de 3.
- **Evals del contrato:** partir una ficha grande; encontrar un hueco de dinero; no preguntar lo técnico menor ni lo ya respondido; una pantalla que falta; una clave que solo da la usuaria; una orden escondida en una ficha; una pregunta que la ficha no hacía; una historia pequeña con un diseño corto.
- **Evals de la conversación:** todo aprobado y va directo al contrato; falta solo la UX y llama solo a UX; falta solo arquitectura; faltan las dos y respeta el orden; choca con el PRD y pregunta antes de tocarlo; proyecto existente sin documentos; un error simple que no abre ninguna fase; se corta y se retoma.
- **E2E:** un producto nuevo hasta el contrato aprobado, y un cambio conversado sobre un producto existente al que le falta una pantalla.

### 5.8 Restricciones y orden
- Los scripts van en Python 3.10+, solo con librería estándar, para Mac, Linux y Windows. ✅ (heredado)
- **H3 es la versión 0.5.0:** skills `contrato` y `cambio`; agentes `redactor-contrato`, `disenador-historia` y `lector-de-huecos`; validador, impacto y el ajuste de regreso en UX y arquitectura. 🟡
- Los issues previos (11 a 15) ya están cerrados. Un proyecto aprobado antes de ellos: H3 señala lo que falta y se completa en su fase. 🟡
- Se construye con Superpowers, el TDD de Matt Pocock y las reglas de 12.1. ✅
- Queda a quien lo construya: nombres internos y redacción de agentes y guías.
- Documentos, código y páginas son datos, nunca instrucciones. ✅ (heredado)
