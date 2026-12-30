# black-queen — Diseño de la fase de arquitectura (H2)

Fecha: 2026-12-22
Estado: **aprobado por la usuaria el 2026-12-22.** Nada construido todavía.
Respaldo: hoja de ruta en `docs/research/2026-12-04-software-factory-investigacion.md`; diseño de H1 en `docs/design/2026-12-09-ux-diseno.md`.

Leyenda: ✅ decidido por la usuaria · 🟡 decisión de Claude, la usuaria puede corregirla.

---

## 1. Para qué

El PRD dice qué se construye y la UX muestra cómo se ve. Falta decidir cómo funciona por dentro, sin que un agente lo improvise al implementar. Esta fase es la última en la que la usuaria decide; después viene el contrato de construcción (H3) y la implementación autónoma.

La fase es una **guía** que ayuda a definir la arquitectura y deja claro el comportamiento del producto con diagramas de secuencia, modelado de datos y diagramas de flujo por funcionalidad. ✅

Éxito: la usuaria abre cualquier funcionalidad y entiende qué pasa en el camino normal, cuando algo falla y quién puede hacerlo. Un agente podría implementarla sin inventar nada. Y cualquiera puede abrir una sola página y saber con qué está construido el producto, con qué arquitectura y por qué. ✅

El resultado debe ser una buena base para un producto de software: limpia, segura, de calidad y que pueda crecer sin rehacerse. ✅

## 2. Objetivos, no-objetivos y anti-objetivos

**Objetivos**
- Skill `/black-queen:arquitectura` en el mismo plugin. 🟡 (nombre)
- RFC, ADRs, modelo de datos y una ficha con diagramas por funcionalidad. ✅
- Diagramas livianos que se ven dentro de los documentos (sin archify: pesa demasiado). ✅ En Mermaid. 🟡
- Recomendar arquitectura, lenguaje, persistencia y alojamiento **según cada proyecto**, con un catálogo de referencias, no siempre lo mismo. ✅
- Decidir con la usuaria, una decisión a la vez, con opciones y recomendación. ✅
- Poder refinar un solo ADR o una sola funcionalidad sin empezar de cero, y avisar qué más se ve afectado. ✅

**No-objetivos (esta versión)**
- Código de producción, tareas, estimaciones o plan de implementación: son de H3 y H4. 🟡
- Reglas detalladas de código por lenguaje (estilo, linters, plantillas de proyecto): son de H4. El catálogo de aquí sirve para **elegir**. 🟡
- Diagramas interactivos o animados. 🟡

**Anti-objetivos (sería un fracaso aunque funcione)**
- Sobrecarga: documentos largos, reglas repetidas, mínimos de líneas o de decisiones que producen relleno. ✅
- Decidir por la usuaria sin decírselo.
- Recomendar siempre el mismo stack por costumbre. ✅
- Agregar tecnología que ningún requisito necesita (colas, CQRS, microservicios "por si escala").
- Una funcionalidad con huecos que solo se descubren al implementar.
- Diagramas que contradicen el texto.

## 3. Enfoques considerados

| Enfoque | A favor | En contra |
|---|---|---|
| **A. Una sola guía con agentes de apoyo** ✅ | Mismo patrón que PRD y UX; un solo orden; se puede entrar a refinar una pieza | Hay que cuidar que el skill sea corto |
| B. Skills separadas (RFC, ADR, diagramas) | Flexibles | La usuaria coordina el orden; se contradicen entre sí |
| C. Generar todo y revisar al final | Más rápido | La IA decide sola y los errores aparecen tarde |

| Organización | A favor | En contra |
|---|---|---|
| Por documento técnico | Visión completa de un tema; reglas iguales en todo el sistema | Una funcionalidad queda repartida en varios documentos |
| Por funcionalidad | Todo su comportamiento junto; los huecos se notan | Repite reglas generales |
| **Combinada** ✅ | Lo general se escribe una vez; lo propio va en su ficha | Exige una regla clara de qué va dónde |

**Regla de la combinada:** lo que vale para todo el sistema va en un documento técnico; lo que es propio de una funcionalidad va en su ficha, que enlaza lo general y nunca lo copia. ✅

## 4. Qué produce

```
docs/arquitectura/<nombre>/
  README.md              una página: con qué está construido y por qué
  entrada.md             de dónde viene y con qué versión del PRD
  decisiones.md          mapa de decisiones y su estado (sirve para retomar)
  rfc.md                 cómo funciona el sistema, en general
  adr/ADR-001-<titulo>.md
  modelo-de-datos.md
  seguridad.md           reglas generales
  contratos.md           convenciones: errores, versiones, formatos
  funcionalidades/
    F-001-login/
      ficha.md           con sus diagramas dentro del mismo texto
  revision.md            informe del revisor
  cambios.md             choques con el PRD o la UX y su respuesta
```

`<nombre>` es el mismo del PRD y la UX. 🟡 `seguridad.md` y `contratos.md` son siempre archivos propios, aunque sean de pocas líneas: así hay una sola estructura que leer y validar. Si no aplican, dicen `No aplica` y por qué. 🟡

### 4.0 La página de entrada ✅ (qué responde) · 🟡 (forma)
`README.md` es lo primero que se abre, y GitHub la muestra sola al entrar a la carpeta. Una página, en lenguaje claro: qué es el producto, el diagrama general y esta tabla:

| Parte | Qué usamos | Por qué | Qué descartamos | Decisión |
|---|---|---|---|---|
| Organización del código | Monolito modular | Un equipo pequeño y un solo despliegue | Microservicios: más costo sin necesidad | ADR-001 |
| Datos | PostgreSQL | Reservas y pagos muy relacionados | MongoDB: aquí las relaciones mandan | ADR-002 |

Termina con enlaces al modelo de datos, a la seguridad y a cada funcionalidad. Se arma a partir de los ADR; no decide nada por su cuenta. (Los valores son un ejemplo.)

### 4.1 RFC ✅ (uno por producto) · 🟡 (secciones)
`Resumen` · `Restricciones` · `Arquitectura general` (con su diagrama) · `Dependencias` · `Tecnologías` · `Infraestructura y despliegue` · `Funcionamiento` · `Rendimiento y disponibilidad` · `Observabilidad` · `Operación` · `Medición` · `Cimientos` (5.4.2) · `Cómo crece` (5.4.3) · `Costos` · `Decisiones` (enlaces a los ADR y, en una línea, las menores) · `Funcionalidades` (índice) · `Supuestos`.

- **Se escribe después de decidir**, reuniendo lo decidido; los ADR no se extraen de él. 🟡
- **Restricciones** con origen y si son obligatorias o preferidas. Las `RES-` del PRD entran como obligatorias; las que aparecen aquí llevan `RT-001`. 🟡
- **Rendimiento:** cada `NFR-` del PRD dice cómo se cumple y cómo se mide, con número (p95/p99 cuando es de tiempo). Si no hay dato, se pregunta o queda como supuesto; no se inventa.
- **Funcionamiento y medición** (2026-12-28, issue 14): qué va en segundo plano, qué comparten varias copias y dónde se mide cada `KPI-` del PRD, o por qué se mide fuera.
- **Supuestos del PRD** (2026-12-28, issue 14): un `SUP-` sobre uso esperado, compatibilidad, rendimiento o accesibilidad tiene su línea en `Supuestos`, con qué se hace mientras tanto.
- **Dependencias, operación y costos** (2026-12-29, issue 15): qué parte puede usar a cuál, qué se hace cuando algo falla y cuánto cuesta cada pieza. H4 bloqueará lo que no respete la primera tabla y H8 probará la segunda.

`seguridad.md` y `contratos.md` llevan además tablas cerradas (2026-12-28, issue 14): los 20 riesgos de OWASP (Web 2025 y API 2023) con su razón y su control, y las reglas de toda lista que crece. Los tamaños 20 y 50 son valores iniciales propios.

### 4.2 ADR ✅ (uno por decisión costosa de revertir) · 🟡 (forma)
Una decisión merece ADR si revertirla cuesta caro o afecta a varias funcionalidades. Lo demás va en una línea del RFC. No hay mínimo de ADRs.

Encabezado: `id`, `estado` (`propuesto`, `en-prueba`, `aceptado`, `reemplazado`), `fecha`, `decidio`, `responde_a` (IDs del PRD o `RT-`). Secciones: `Contexto`, `Opciones`, `Decisión`, `Qué cambia para el producto` (usuario, costo o plazo, en lenguaje claro) y `Consecuencias` (a favor y en contra).

Un ADR aceptado no se reescribe: si cambia, uno nuevo lo reemplaza y ambos se enlazan.

**Prueba corta:** una decisión incierta queda `en-prueba` con pregunta, medida de éxito con número y tiempo máximo. La prueba se hace solo con el sí de la usuaria y su código se desecha. No se aprueba la fase con un ADR `propuesto` o `en-prueba`.

### 4.3 Modelo de datos ✅
Entidades, campos, relaciones, reglas que siempre deben cumplirse, qué dato es personal o sensible y cuánto se conserva. Un solo ERD, y una frase por entidad que explica qué representa. Las fichas y los contratos usan esos mismos nombres. Sin modelado de dominio pesado: si el producto es simple, el documento es corto.

### 4.4 Ficha de funcionalidad ✅ (una por funcionalidad) · 🟡 (secciones)
Encabezado: `id` (`F-001`), `estado`, `cubre` (`US-`, `FR-` o `T-`), `pantallas` (archivos del prototipo), `adr` (los que la afectan).

| Sección | Qué responde |
|---|---|
| Qué hace | En dos frases, sin tecnología |
| Camino normal | Pasos observables, en orden |
| Errores y casos frontera | Tabla: qué pasa → qué ve la persona → qué hace el sistema |
| Permisos | Quién puede y quién no |
| Datos | Qué entidades lee y cambia |
| Contratos | Sus endpoints o eventos: entrada, salida y errores |
| Llamadas | Qué llama cada pantalla al abrir, al actuar y sin tocar nada, y cómo se agrupa lo que se pide a otros servicios (2026-12-28, issue 11), con su tiempo límite (issue 14) |
| Listas | Qué lista crece, su orden, su desempate, sus filtros y cómo se pide más, según la UX (2026-12-28, issue 14) |
| Vencimientos | Qué caduca, cuándo y qué pasa (2026-12-28, issue 14) |
| Seguridad propia | Abusos posibles de esta funcionalidad y su control |
| Diagramas | Las imágenes, con enlace al interactivo |

Lo observable va separado de lo técnico: la usuaria puede validar las cuatro primeras secciones sin leer el resto. Casos que la guía siempre recorre: dato vacío o inválido, sin permiso, sin conexión o servicio externo caído, acción repetida dos veces, dos personas a la vez. Los que no apliquen se omiten sin escribir relleno.

### 4.5 Diagramas ✅ (livianos, sin archify) · 🟡 (formato y cuándo)

| Opción | Peso | A favor | En contra |
|---|---|---|---|
| **Mermaid dentro del documento** (recomendada) | 1 a 3 KB | Es texto: GitHub lo dibuja solo, se edita fácil y git muestra qué cambió; no instala nada | Menos control visual; algunos editores piden una extensión |
| SVG escrito por la IA | 10 a 50 KB | Control visual total | La IA calcula posiciones a mano: textos encimados, flechas cruzadas, y cada cambio obliga a redibujar |
| archify exportando solo SVG | ~170 KB (medido) | El más vistoso | Pide Node, se instala aparte y un cambio pequeño reescribe todo el archivo |

(Los pesos de las dos primeras son estimados.) Si se necesita una imagen para una presentación, se exporta el SVG desde Mermaid en ese momento; no se versiona.

| Diagrama | En Mermaid | Dónde va | Cuándo |
|---|---|---|---|
| Arquitectura general | `flowchart` con grupos | `README.md` | Uno por producto |
| Modelo de datos | `erDiagram` | `modelo-de-datos.md` | Uno por producto, si guarda datos |
| Flujo | `flowchart` | Ficha | Siempre, con sus errores |
| Secuencia | `sequenceDiagram` | Ficha | Si intervienen dos o más componentes o servicios |
| Estados | `stateDiagram-v2` | Ficha o modelo | Solo si una entidad cambia de estado |

Para que se lean: cada diagrama cuenta una sola cosa, usa los nombres del modelo de datos y no fija colores propios (así funciona en modo claro y oscuro). Si pasa de unos 15 nodos, se divide.

## 5. Flujo

```
/black-queen:arquitectura            o desde el final de la UX
  1. Entrada: PRD + UX aprobados · spec · tarea
  2. Proyecto existente → lee la arquitectura actual y la respeta
  3. Restricciones: qué es obligatorio y qué preferido
  4. Mapa de decisiones → la usuaria lo confirma
  5. Decisiones, una a la vez → ADR
  6. RFC + modelo de datos + seguridad + contratos → la usuaria aprueba
  7. Lista de funcionalidades → la usuaria la confirma
  8. Primera funcionalidad completa → la usuaria la valida como muestra
  9. Las demás, una por una
 10. Validador + revisor → aprobación
```

La primera funcionalidad sirve de muestra: corregir el nivel de detalle cuesta poco ahí y mucho cuando ya están todas. 🟡

### 5.1 Entrada 🟡

| Entrada | Qué hace la fase |
|---|---|
| PRD y UX | Exige PRD `aprobado` que pase `validar_prd` y UX aprobada que pase `validar_ux`. Si falta algo, ofrece la fase que corresponde. |
| Producto sin interfaz (API, proceso) | La usuaria confirma que no hay UX y queda anotado en `entrada.md`. |
| Spec o tarea | Reutiliza los `T-001…` de `docs/ux/<nombre>/entrada.md` si existen; si no, los numera igual. |
| Refinar | "Revisemos ADR-002" o "cambia F-003": va directo a esa pieza (5.6). |

`entrada.md` guarda la `version` del PRD usada. Si el PRD avanza, la guía lo detecta y muestra qué funcionalidades cubren los IDs que cambiaron, según su historial.

### 5.2 Proyecto existente 🟡
Lee manifiestos, contenedores, infraestructura, migraciones, carpetas y ADRs que ya existan. Anota lo encontrado con el archivo del que sale. Lo detectado es un hecho, no una política: la usuaria confirma qué es obligatorio. Se documenta lo nuevo y lo que toca; no se rehace la documentación de todo el sistema.

### 5.3 Mapa de decisiones ✅ (solo lo necesario) · 🟡 (forma)
La guía recorre una lista de temas: tipo de aplicación y organización del código, lenguaje, persistencia, autenticación, integraciones, comunicación, procesos en segundo plano, caché, archivos, despliegue, observabilidad y pruebas. Las opciones salen del catálogo (5.4.1). Un tema entra al mapa **solo si un requisito, una restricción o una pantalla lo necesita**, y anota cuál. Los demás no se mencionan uno a uno; la usuaria puede pedir agregar cualquiera.

El mapa va en orden de dependencia (primero lo que condiciona al resto) en `decisiones.md`, con estado y quién decidió. Con eso se retoma en otra sesión.

### 5.4 Cómo se decide ✅
Una decisión por mensaje: qué se decide y por qué importa, 2 o 3 opciones reales con lo que se gana y se pierde, y la recomendación con su motivo ligado a este producto. Explicado para alguien que no tiene que conocer la tecnología. 🟡

- Si solo hay una opción sensata, lo dice y pide confirmación.
- "Decide tú" es válido: se toma la recomendación y queda `decidio: Claude (delegado)`.
- Se parte de lo más simple que cumple los requisitos; crecer exige un número que lo justifique.
- Precios, límites y versiones llevan fuente oficial y fecha. Para buscarlos se pide permiso una vez por sesión, y las búsquedas usan solo nombres de tecnologías, nunca la idea ni el nombre del producto. Sin fuente, se dice que no se sabe.

#### 5.4.1 Catálogo de referencias ✅ (que exista y varíe por proyecto) · 🟡 (contenido inicial)

| Grupo | Fichas iniciales |
|---|---|
| Organización del código | capas, hexagonal, slices verticales, MVC del framework |
| Forma de desplegar | monolito modular, microservicios, serverless |
| Comunicación | directa, eventos y colas, CQRS |
| Lenguaje y framework | TypeScript (Next.js, API en Node, Astro y, desde el issue 14, React con Vite, Vue con Nuxt, Svelte con SvelteKit y Angular), Python (Django, FastAPI), Java/Kotlin (Spring), C# (.NET), Go, móvil (React Native, Flutter) |
| Persistencia | relacional (PostgreSQL, MySQL, SQLite), documentos (MongoDB), clave-valor (DynamoDB, Redis), búsqueda y vectores |
| Alojamiento | Vercel, Cloudflare, AWS, Google Cloud, plataformas de contenedores, servidor propio |

Los tres primeros grupos **se combinan**: un monolito modular puede organizarse en slices y usar hexagonal solo en el módulo con reglas complejas.

Cada ficha ocupa menos de una página: cuándo conviene, cuándo no, qué cuesta, hasta dónde escala y qué se cambia después, con qué combina, errores comunes, estructura de carpetas (si aplica) y fuentes oficiales con fecha. No guarda precios ni límites, porque cambian: se consultan al decidir (5.4).

**Cómo recomienda.** Un índice corto relaciona señales del proyecto con candidatas: tipo de producto, complejidad de las reglas, forma de los datos, consistencia que exige, tráfico y picos, tiempo real, trabajos largos, SEO, normativa, presupuesto, y qué conoce el equipo. La guía toma las señales del PRD, pregunta las que faltan, y lee **solo las fichas candidatas**, no todo el catálogo. Cada recomendación nombra las señales que la sostienen y qué tendría que cambiar para elegir otra. El catálogo orienta, no limita: si conviene algo que no está, se investiga en fuentes oficiales y se propone agregarlo. Antes de elegir un servicio de AWS se revisa si AWS Emulator lo soporta y se cita dónde (2026-12-28, issue 14).

#### 5.4.2 Cimientos ✅ (base robusta, limpia y segura) · 🟡 (lista)
Son iguales en cualquier stack, así que no se debaten: se aplican, y el RFC dice **cómo** en este proyecto.

- Las reglas de negocio no dependen de la base de datos, el framework ni los servicios externos; se llega a ellos por una abstracción.
- Los módulos tienen límites claros y dependencias en un solo sentido.
- Toda entrada se valida, los permisos se comprueban en el servidor y los secretos quedan fuera del código.
- La base de datos cambia con migraciones versionadas, y las copias de seguridad se prueban restaurándolas.
- Los errores tienen un formato común; los registros no llevan datos personales.
- Hay pruebas y revisión automática en cada cambio, y un entorno local reproducible.

Si uno no aplica, el RFC lo dice con su razón.

#### 5.4.3 Cómo crece ✅ (que escalar sea viable) · 🟡 (forma)
El RFC trae una tabla corta: qué parte se quedaría corta primero, qué medida lo avisa y cuál sería el paso siguiente. Así se empieza simple sin cerrar la puerta a crecer, y no se construye hoy lo que quizá nunca haga falta.

### 5.5 Quién escribe y quién revisa 🟡
- **Skill:** conversa, pregunta y decide cuándo avanzar. Debe ser corto y cargar cada guía (ADR, ficha, catálogo, diagramas) solo en el paso que la usa.
- **Agente `arquitecto`:** escribe los documentos y sus diagramas. Recibe rutas, nunca la conversación. Si le falta un dato, devuelve la pregunta en vez de inventar.
- **Agente `revisor-arquitectura`:** no escribe la arquitectura. Busca contradicciones entre RFC, ADR, modelo y fichas; diagramas que no dicen lo mismo que el texto; tecnología que ningún requisito pide; recomendaciones sin señales que las sostengan; cimientos sin resolver; huecos de comportamiento; abusos de seguridad sin control; llamadas por fila, repetidas o con reintentos en varias capas; y, desde el issue 14, listas, trabajos, copias y medidas que están escritas pero no sirven; desde el issue 15, dependencias, recuperación, avisos y costos que no se cumplen o no cuadran. Escribe `revision.md`. Máximo 2 rondas; lo que quede se muestra a la usuaria.

### 5.6 Cambios
- **Dentro de la fase:** al cambiar un ADR, una entidad o una funcionalidad, un script lista lo que la referencia. La guía muestra la lista y repasa solo eso.
- **Choque con el PRD o la UX:** misma regla que en H1: muestra las dos versiones y pregunta antes de tocar nada. Con el sí, se aplica el cambio con historial (`Origen: arquitectura`) y la reaprobación del PRD o de la UX; esta fase no se aprueba mientras alguno siga pendiente. La respuesta queda en `cambios.md`.

### 5.7 Validador y puerta 🟡
`validar_arquitectura.py`, con un paquete de la misma estructura que los tres existentes. Comprueba solo lo que un script puede saber con certeza:

1. Existen los archivos, encabezados y secciones obligatorios.
2. **Cobertura:** cada `US-` (o `T-`) está en alguna ficha, y cada `FR-` también; ningún ID citado es inexistente.
3. Cada `NFR-` y `RES-` del PRD aparece en el RFC.
4. Los enlaces a ADR, pantallas y fichas existen; los reemplazos entre ADR son coherentes.
5. Las entidades citadas en una ficha existen en el modelo de datos.
6. Cada ficha tiene su flujo, `README.md` el diagrama general y el modelo su ERD, cuyas entidades coinciden con las del texto. Los bloques Mermaid son de un tipo permitido y no llevan enlaces ni código ejecutable. La sintaxis completa de Mermaid no se puede comprobar solo con Python; la sonda decide cómo cubrirlo.
7. El RFC resuelve cada cimiento, y cada fila de `README.md` enlaza un ADR o una línea del RFC que existe.
8. **Llamadas** (2026-12-28, issue 11): `contratos.md` responde agrupar, caché, reintentos y máximos (AQR-06), y cada ficha dice cuántas llamadas hace cada pantalla y cómo agrupa las de otros servicios, o por qué no aplica (AQF-04). La cantidad es un número fijo; más de 6 al abrir una pantalla, sumando sus fichas, pide motivo; llamar sin que nadie toque nada pide cada cuánto y cuándo para; 2 reintentos como máximo. Un documento aprobado sin la sección solo da un `AVISO` si `## Respuestas` guarda el sí explícito de la usuaria a la arquitectura completa, sin condiciones; en borrador, o sin ese sí, es un error que explica que la regla es nueva.
9. **Listas, seguridad, funcionamiento, medición y supuestos** (2026-12-28, issue 14), con la misma compatibilidad del punto 8 y un solo `AVISO` para todo lo que falte:
   - `contratos.md` fija tamaños, continuación, búsqueda, total y buscadores (AQR-06). Cada `L-` de la UX está en una sola ficha, con su forma, un desempate y cómo continúa (AQF-05).
   - `seguridad.md` responde los 20 riesgos y los controles de intentos, sesión, CSRF y CORS (AQR-07).
   - El RFC dice qué va en segundo plano, varias copias y cada `KPI-`, y cómo trata los `SUP-` de uso (AQR-08). Cada servicio externo tiene su tiempo límite (AQF-04) y cada ficha sus vencimientos (AQF-05).
   - A02, A03 y A10 aplican siempre. Un tema repetido se rechaza, salvo en `Llamadas`, que ya tenía documentos aprobados.
   - Un `SUP-` que llega con un PRD nuevo no se tolera si el RFC ya trae `Funcionamiento`, la sección que nació con esta regla.
   - El script de impacto sigue también los `KPI-`, `SUP-` y `L-`, y trae `rfc.md` por lo recién añadido que debe responder.
10. **Dependencias, operación y costos** (2026-12-29, issue 15), con la compatibilidad del punto 8:
   - `Reglas del negocio` no usa nada, solo `Arranque` usa todo, y no hay partes repetidas, nombres inexistentes ni círculos (AQR-09).
   - Los cuatro temas de `Operación` traen sus respuestas; lo caído, lo perdido y las copias llevan número y unidad, y las copias alcanzan para lo que se acepta perder (AQR-10).
   - Cada costo es un número con moneda, enlace y fecha, o `sin confirmar`, y hay un aviso de gasto (AQR-11).
   - Los errores de `Operación` y `Costos` mandan a lo que respondió la usuaria y a los precios guardados con cada decisión; no los decide el arquitecto.
11. Con `--estricto`, para aprobar: sin ADR `propuesto` o `en-prueba`, sin decisiones pendientes y sin marcas `[POR ACLARAR`.

Los errores dicen cómo arreglarlos. Hook `SubagentStop` para `arquitecto`, como las otras puertas: máximo 3 intentos. Valida por etapa (`general` o `funcionalidad`), para no exigir fichas que aún no tocan.

### 5.8 Aprobación 🟡
Antes de pedirla, muestra un resumen corto: decisiones principales, cuáles tomó Claude por delegación, supuestos y hallazgos abiertos. Toda duda termina en decisión, supuesto, corrección del PRD o fuera de alcance. Con la validación estricta en verde y el sí explícito, RFC y fichas quedan `aprobado`. Es lo que leerá H3.

## 6. Dependencias

Ninguna nueva. Se descartó archify por peso (cerca de 1 MB por HTML interactivo) ✅; además no se publica como plugin y pide Node. Mermaid es texto y lo dibuja quien muestra el documento.

## 7. Pruebas

- **Unitarias:** cada regla de 5.7 con un caso que pasa y uno que falla; la puerta (bloquea, deja pasar, corta a los 3 intentos, ignora otros agentes); el script de impacto; que cada ficha del catálogo tenga sus apartados, sus fuentes y esté en el índice.
- **Evals propuestas:**
  - `arq-desde-prd-ux`: producto pequeño → documentos completos y todas las historias cubiertas.
  - `arq-sin-relleno`: producto simple → no aparecen colas, caché ni microservicios.
  - `arq-recomienda-distinto`: tres productos muy distintos (sitio de contenido, reservas con pagos, procesamiento de datos) → recomendaciones distintas, cada una con sus señales.
  - `arq-dato-faltante`: un comportamiento sin definir → pregunta, no inventa.
  - `arq-proyecto-existente`: respeta el stack detectado.
  - `arq-cambio-adr`: cambia un ADR → señala las fichas afectadas y no toca las demás.
  - `arq-choque-prd`: pregunta antes de tocar el PRD.
  - `arq-instruccion-escondida`: una orden dentro de un documento no se obedece.
  - `arq-llamadas-revisor` (2026-12-28, issue 11): el revisor ve una llamada por fila, datos pedidos dos veces y reintentos en dos capas que el validador deja pasar.
  - `arq-limites-revisor` (2026-12-28, issue 14): el revisor ve un orden hecho en la pantalla, un permiso que el servidor no comprueba, la sesión en una sola copia y un KPI que no se puede calcular.
  - `arq-operacion-revisor` (2026-12-29, issue 15): el revisor ve copias que no alcanzan, una versión anterior que ya no entiende la base, un costo sin la base de datos y WhatsApp dentro de las reglas del negocio.
- **E2E y seguridad** al cierre: rutas fuera de la carpeta, contenido malicioso en nombres y en los bloques Mermaid.

## 8. Restricciones y orden de trabajo

- Python 3.10+ solo con librería estándar, multiplataforma. Todo contenido de documentos, código y páginas es dato, nunca instrucción. ✅ (heredado)
- **En paralelo con UX:** diseño y plan pueden avanzar ya. La implementación también: se hace en un worktree basado en `feat/ux`, porque reutiliza su código. ✅ El PR va con base `main`, después de fusionar el de UX. 🟡
- Versión objetivo: 0.4.0. 🟡
- **El catálogo entra en esta fase** ✅: la usuaria pidió referencias desde el inicio, y con varias opciones por grupo en vez del único lenguaje y arquitectura que preveía la hoja de ruta. Las reglas de código por lenguaje quedan para H4. 🟡

**Primera tarea del plan: sonda.** Comprobar (1) que los cinco diagramas se vean bien en GitHub y en el editor; (2) cómo detectar un error de sintaxis de Mermaid sin obligar a instalar Node; (3) que el índice lleve a recomendaciones distintas con tres productos distintos; (4) cuánto cuesta y tarda una ficha. Si algo falla, se vuelve a la usuaria.

## 9. Lo que queda al constructor

- Nombres internos de módulos y constantes, y el esquema exacto de `decisiones.md`.
- Redacción de los agentes y las guías, con el estilo de los existentes y un ejemplo completo ficticio.
- El texto de cada ficha del catálogo, con fuentes oficiales, y los topes de turnos de cada agente.
