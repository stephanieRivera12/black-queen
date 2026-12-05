# black-queen — Investigación inicial para la fase PRD

Fecha: 2026-11-16
Estado: investigación hecha, diseño NO empezado. Nada construido todavía.
Origen: sesión abierta por error en la carpeta `emulator-wds-on-mac`; se trasladó aquí.

---

## 1. La idea (en palabras de la usuaria, resumida)

**black-queen** es un flujo de desarrollo completo, construido por fases y de a poco:

1. **PRD** (fase inicial, la primera que construimos)
2. **UI**
3. **RFC + ADRs**
4. **Historias de usuario** (ya con la UI y lo decidido en RFC/ADRs)
5. **Implementación** (muy completa: reglas de SonarQube, reglas de arquitectura, respeta el RFC)

Requisitos transversales que pidió:

- Un harness con revisión al terminar cada paso.
- Lo más determinístico posible.
- Memoria y reglas de IA.
- Proceso ligero, pero que produzca código de calidad.
- Flexible para casos reales:
  - poder empezar por implementación para algo ya definido;
  - poder refinar solo un RFC;
  - si cambia algo en RFC/ADRs que afecta la UI, que lo avise y lo arregle, sin volver a empezar de cero.
- Quiere mucha guía: que se explique cada paso y el porqué de cada decisión (RAG, etc.).
- Irá mostrando herramientas e ideas que le gustan en cada fase.

### Lo que pidió para el plugin de PRD

- Crear un PRD completo, con historias de usuario y todas las normas de product management, revisadas contra expertos.
- Conjunto de subagentes, cada uno con su responsabilidad.
- Revisión (harness) al terminar cada paso.
- Instrucciones con ejemplos, evals y una evaluación final del PRD.
- Entradas admitidas:
  1. texto contando una idea + respuestas a preguntas;
  2. archivos + texto explicativo;
  3. un PRD existente → detectar qué falta, completar con preguntas, salir en nuestra plantilla;
  4. link de una página + texto explicativo.
- Salida: siempre nuestra plantilla.

---

## 2. Diagrama del flujo completo

```
 ENTRADAS: idea en texto · archivos · PRD existente · link + explicación
     │
     ▼
 ┌───────┐   ┌──────┐   ┌────────────┐   ┌────────────┐   ┌─────────────────┐
 │ 1 PRD │ → │ 2 UI │ → │ 3 RFC+ADRs │ → │ 4 Historias│ → │ 5 Implementación│
 └───┬───┘   └──┬───┘   └─────┬──────┘   └─────┬──────┘   └────────┬────────┘
   revisión   revisión     revisión         revisión       revisión + SonarQube
                                                           + reglas de arquitectura
 ──────────────────────────────────────────────────────────────────────────────
 Transversal: memoria · reglas de IA · trazabilidad (REQ → pantalla → ADR → historia → código)
 Flexible: se puede entrar por cualquier fase; si cambia un RFC o ADR, avisa
 qué UI o historias quedan afectadas y arregla solo eso.
```

---

## 3. Hallazgos

### 3.1 Trendshift (día, semana, mes, año)

**No hay ningún repositorio de PRD en tendencia en ningún rango.** Tampoco de product management ni de spec-driven development como tal. Es un hueco.

Lo que domina son colecciones de skills y harnesses:

| Rango | Repos relevantes |
|---|---|
| Año | `obra/superpowers` (#2, metodología de desarrollo con skills), `mattpocock/skills` (#5), `affaan-m/ECC` (#6, harness con skills, memoria y seguridad), `msitarzewski/agency-agents` (#9, personas de agentes), `anthropics/skills` (#10), `deepseek-ai/deepseek-harness` (#11), `thedotmack/claude-mem` (#18, memoria persistente), `Graphify-Labs/graphify` (#19, grafo de conocimiento de código y docs), `garrytan/gstack` (#20, 23 herramientas por rol: CEO, diseñador, EM, QA) |
| Mes | `mattpocock/skills` (#24), `google/elephant-goldfish-model` (#14, diseñar y revisar software con agentes), `cloudflare/security-audit-skill` (#18, auditoría multi-fase con hallazgos verificados), `meta/astryx` (#8, design system listo para agentes), `heydamir/unslop` (#10, skill de UI) |
| Semana | `NVIDIA/SkillEvaluator` (#8, evals de skills), `alibaba/open-code-review` (#17, revisión híbrida determinista + LLM), `Tencent/LoopForge` (#14, workflows de agentes con puertas de aprobación humana), `GoogleChrome/modern-web-guidance` (#3) |
| Día | `backnotprop/plannotator` (#18, planificar/anotar/revisar con agentes), `NVIDIA/SkillEvaluator` (#15), `alibaba/open-code-review` (#21) |
| Topic AI skills | `vaibhav-space/my-ai-coding-workflow` (instrucciones + skills + pipeline de revisión en 3 etapas) |

Piezas que nos sirven directamente:
- `NVIDIA/SkillEvaluator` → para los evals del plugin.
- `alibaba/open-code-review` → patrón "determinista + LLM" para las revisiones.
- `Tencent/LoopForge` → puertas de aprobación humana entre pasos.

Nota: Trendshift muestra un número sin etiqueta junto a cada repo; no se pudo confirmar si son estrellas o un puntaje.

### 3.2 AWS — Kiro

- Cada spec produce tres archivos: `requirements.md` (qué), `design.md` (cómo), `tasks.md` (tareas).
- Los requisitos se escriben en **notación EARS** (formato estructurado y comprobable). Kiro no la inventó.
- Flujo con puertas: una persona aprueba cada fase antes de la siguiente. Hay un paso "Analyze Requirements" antes del diseño.
- Dos entradas: **Requirements-First** y **Design-First** (deriva requisitos de un diseño existente).
- Al editar `requirements.md` y pulsar Refine, actualiza diseño y tareas → es el comportamiento de "cambio sin empezar de cero" que queremos.
- Pendiente: no se encontró la referencia oficial completa de los patrones EARS en kiro.dev.

### 3.3 Alibaba — Qoder (Quest, modo spec-driven)

- Spec con 4 secciones: descripción del requisito, solución de diseño, desglose de tareas, criterios de aceptación.
- Preguntas de aclaración en **formato de opción múltiple**.
- Se salta la spec para prototipos o sitios simples.
- La spec se modifica conversando, no editando a mano.
- No verificado: un comando `/generate-structured-prd` que mencionan reseñas de terceros.

### 3.4 Alibaba — equipo AMAP ("Farewell to Vibe Coding")

Problemas que reportan:
- La IA improvisa implementaciones que chocan con la arquitectura.
- Instrucciones vagas → más rondas de corrección que escribir a mano.
- Las restricciones dichas al inicio se pierden en sesiones largas.
- **Subieron el código generado por IA del 53% al 80–90% y la entrega no se aceleró**; el costo se movió a revisión, depuración y retrabajo.
- Caso real: un cambio reordenó parámetros de una interfaz central; los tests pasaron y tres servicios fallaron en producción.

Su modelo de harness, 4 pilares:
1. **Ingeniería de contexto**: un índice (README) como única fuente de verdad, docs cargados bajo demanda. No RAG plano.
2. **Restricciones de arquitectura con chequeos físicos**: la violación falla antes de entregar.
3. **Bucles de retroalimentación**: los errores humanos repetidos se convierten en reglas.
4. **Supervisión humana**: la persona define límites de negocio y resuelve ambigüedad.

Base de conocimiento en 3 capas: proyecto, tecnología, activos (componentes, plantillas, PRDs históricos).

### 3.5 Benchmark de frameworks de specs (Uvik, Q4 2026)

50 tickets Python reales, mismo modelo, revisor a ciegas.

| Brazo | Merges | Costo por ticket | Tiempo mediano | Defectos en revisión |
|---|---|---|---|---|
| Spec Kit | 80% | $3.33 | 44 min | 0.57 |
| Kiro | 82% | $2.35 | 41 min | 0.39 |
| BMAD | 82% | $4.23 | 55 min | 0.49 |
| OpenSpec | 84% | $2.71 | 36 min | 0.40 |
| Sin spec | 72% | $2.43 | 29 min | 0.86 |

- La diferencia entre frameworks está dentro del ruido (±10 puntos). **No importa cuál framework.**
- **Sí importa lo completa que está la spec**: specs con 6+ de 8 puntos del checklist → 89.3% de merges; las débiles → 60%.
- Las specs ayudan sobre todo en features y pipelines de datos; casi nada en bugs, refactors y tests.
- La fase de spec consume 28–44% de los tokens.
- Regla que proponen: spec cuando el cambio toca 3+ archivos, tiene 4+ criterios de aceptación o cruza límites; sin spec para cambios pequeños.
- Cautela: Uvik vende servicios relacionados; un equipo, un modelo, solo Python.

### 3.6 Críticas de la comunidad

- Queja principal: **peso**. Mucho tiempo leyendo markdown largo; Spec Kit "demasiado lento" para una CLI pequeña.
- "Es waterfall con markdown en vez de UML."
- Matt Pocock: frameworks como GSD, BMAD y Spec-Kit **quitan el control** al desarrollador; prefiere skills pequeños y componibles.
- Defensa (Marc Brooker, Thoughtworks): el problema no es la spec, es congelarla y planificar largo antes de tener feedback.
- Thoughtworks describe OpenSpec como iterativo y agnóstico, frente a BMAD (rígido) y Kiro (atado al IDE).
- No se encontraron hilos de Reddit ni comentarios específicos sobre BMAD.

### 3.7 Skills y plugins de PRD existentes (no auditados)

- `mattpocock/skills`: flujo `/grill-me` → `/to-spec` → `/to-tickets` → `/implement` (con `/tdd` y `/code-review`). Convierte la conversación en spec; no entrevista.
- `ognjengt/founder-skills` (prd-generator): preguntas de aclaración, salida pensada para agentes.
- `jamesrochabrun/skills` (prd-generator).
- `indrasvat/claude-code-skills` (prd-generator con bucle de implementación autónomo).
- `buildermethods/bm-skills` (bm-prd-creator): borrador primero, luego preguntas.
- `snarktank/ralph` (prd), `github/awesome-copilot` (prd).
- Spec Kit: `/speckit-constitution`, `specify`, `plan`, `tasks`, `implement`, `converge` (repite hasta "Converged"); también clarify, analyze y checklist.
- BMAD v6: Clarify → Plan → Build and verify → Learn and adjust; "empieza por donde quieras", proceso "del tamaño del trabajo".

Ya instalados en la máquina de la usuaria: `write-prd`, `pm-product-discovery`, `pm-product-strategy`, `mattpocock-skills`, `superpowers`.

### 3.8 Normas de PM (lo poco que salió, fuentes débiles)

- **No-objetivos**: varias fuentes los consideran la parte más valiosa; escribir primero lo que queda fuera.
- **Métricas de éxito**: `[Métrica]: [Línea base] → [Objetivo] para [Fecha]`, más métricas de guarda (lo que no debe empeorar). Resultados, no entregas.
- **Criterios de aceptación**: Given / When / Then.
- Plantilla común: problema, objetivos, no-objetivos, historias, alcance, métricas, dependencias, riesgos, plan de lanzamiento.

### 3.9 Investigación complementaria (segunda sesión, 2026-11-16)

**Spec Kit — plantilla de spec** (fuente primaria, `templates/spec-template.md`):
- Secciones: User Scenarios & Testing (obligatoria) → Requirements (obligatoria: Functional Requirements + Key Entities) → Success Criteria (obligatoria) → Assumptions.
- Historias: `### User Story 1 - [Título] (Priority: P1)`, cada una con *Why this priority*, *Independent Test* y escenarios Given/When/Then. "Each user story/journey must be INDEPENDENTLY TESTABLE".
- IDs: `FR-001` (requisitos funcionales, "System MUST …") y `SC-001` (criterios de éxito).
- Marcador `[NEEDS CLARIFICATION: …]` en línea para lo no especificado → un script puede contarlos.
- Criterios de éxito "technology-agnostic and measurable".

**EARS** (fuente primaria, Alistair Mavin):
- Sintaxis general: `While <precondición>, when <disparador>, the <sistema> shall <respuesta>`. El orden de las cláusulas es fijo.
- Seis patrones: Ubicuo (`The … shall …`), Por estado (`While`), Por evento (`When`), Opcional (`Where`), No deseado (`If … then`), Complejo (combinación).
- Por tener palabras clave fijas, **un script puede validar la forma de cada requisito** (determinista).

**BMAD — checklist de PM** (mirror npm v4.43.1; no se pudo abrir docs.bmad-method.org):
- 9 categorías: problema y contexto, alcance MVP, UX, requisitos funcionales, no funcionales, épicas e historias, guía técnica, transversales (datos, integraciones, operación), claridad y comunicación.
- Estado por categoría: PASS (≥90%), PARTIAL (60–89%), FAIL (<60%).
- Informe final: % de completitud, alcance MVP (Too Large / Just Right / Too Small), preparación para arquitectura, problemas por prioridad (Blocker/High/Medium/Low).
- Decisión final: "READY FOR ARCHITECT" o "NEEDS REFINEMENT" → buen modelo para nuestra puerta entre fases.

**Marty Cagan (SVPG)** — los cuatro riesgos: valor, usabilidad, factibilidad y viabilidad. PM responde por valor y viabilidad; diseño por usabilidad; tech lead por factibilidad. No se encontró una postura de Cagan sobre el PRD como documento.

**Amazon PR/FAQ (Working Backwards)**: comunicado de prensa ficticio del lanzamiento + FAQ externa (clientes) e interna (equipo). Fuentes secundarias; la primaria es el libro de Bryar y Carr.

**INVEST** (Bill Wake, 2003, xp123.com): Independent, Negotiable, Valuable, Estimable, Small, Testable. "Stories are not specifications, but solution ideas we explore together."

**Teresa Torres**: Opportunity Solution Tree de 4 niveles (resultado → oportunidades → soluciones → pruebas de supuestos). La mayoría de los equipos no prueba sus supuestos.

**Lenny Rachitsky**: la plantilla 1-pager está tras paywall; solo hay copias en Notion y Miro (problema, cómo se ve el éxito, por qué vale la pena, plazo). No verificado contra su texto.

**`write-prd` instalado** (adaptado de phuryn/pm-skills, MIT):
- Lean por defecto: 600–1.000 palabras, 8 secciones (Resumen, Contactos, Contexto, Objetivo con Key Results SMART, Segmentos, Propuesta de valor JTBD de 6 partes, Solución, Lanzamiento con no-objetivos).
- Máximo 3 preguntas antes de escribir (problema, usuarios, métricas). "Don't invent": lo desconocido va a supuestos.
- Coherencia interna: la Solución entrega el *How* de la propuesta de valor y los Key Results miden el *What after*.
- Tiene un modo "revisar PRD existente" (huecos primero, luego recortes) → encaja con nuestra entrada 3.
- No tiene: IDs trazables, requisitos EARS, criterios Given/When/Then, validación por script ni evals.

### 3.10 Claude Code: plugins, subagentes, hooks y evals (docs oficiales, 2026-11-16)

**Estructura del plugin**
- `.claude-plugin/plugin.json` (solo `name` es obligatorio). El resto va en la raíz: `skills/<nombre>/SKILL.md`, `agents/*.md`, `hooks/hooks.json`, `bin/`, `scripts/` (esta última es solo una convención).
- `${CLAUDE_PLUGIN_ROOT}` apunta a los archivos del plugin y cambia al actualizarlo. `${CLAUDE_PLUGIN_DATA}` guarda estado y sobrevive a las actualizaciones. `${CLAUDE_PROJECT_DIR}` apunta al proyecto.
- Un `CLAUDE.md` en la raíz del plugin **no se carga**; las instrucciones van en skills.
- Para probarlo: `claude --plugin-dir ./plugin`, `/reload-plugins`, `claude plugin validate <ruta> --strict`.

**Subagentes**
- Frontmatter: `name`, `description`, `tools` (lista permitida), `disallowedTools`, `model`, `maxTurns`, `skills` (los precarga), `memory`, `effort`, `isolation`.
- **Los subagentes de un plugin ignoran `hooks`, `mcpServers` y `permissionMode` en su frontmatter.** Las puertas tienen que estar en el `hooks/hooks.json` del plugin.
- Un subagente arranca con contexto limpio: no hereda la conversación. Recibe el mensaje de la tarea y los CLAUDE.md, y devuelve solo su informe final.
- Se pueden anidar hasta 3 niveles; si se quita `Agent` de `tools`, el subagente no puede lanzar otros.

**Hooks (las puertas deterministas)**
- `PreToolUse` bloquea una acción antes de que ocurra (exit 2 o `permissionDecision: "deny"`).
- `Stop` y `SubagentStop` impiden que el agente termine y le devuelven el motivo como siguiente instrucción (exit 2 o `decision: "block"`). Hay que mirar `stop_hook_active` para no entrar en un bucle; hay un tope de 8 continuaciones seguidas.
- `SubagentStop` recibe `agent_type` (para filtrar por subagente) y `last_assistant_message`.
- Exit 1 **no bloquea**; solo exit 2.
- Los hooks del plugin se registran al cargar la sesión, no al invocar un skill.

**Evals (`claude plugin eval`, v2.1.269+)**
- `evals/<caso>/prompt.md` + `graders/*.md`. Tipos de grader: `regex`, `tool_used`, `tool_order`, `file_exists`, `llm` (juez, 2 de 3 votos) y `baseline`.
- Cada caso se ejecuta N veces (3 por defecto) en una sesión aislada y se compara contra una ejecución sin el plugin (WITH / W/OUT / Δ).
- `regex` puede leer el contenido de un archivo generado (`target: {source: file, path}`) → sirve para validar la estructura del PRD producido.
- Comandos: `claude plugin eval init`, `claude plugin eval . --threshold 0.8 --max-cost-usd 20`.

**Skills**
- Frontmatter útil: `description`, `when_to_use`, `allowed-tools`, `disallowed-tools`, `context: fork` + `agent`, `hooks`, `model`.
- Carga progresiva: al principio solo se ve la descripción; los archivos de referencia se leen cuando el SKILL.md los menciona; los scripts se ejecutan, no se cargan (`${CLAUDE_SKILL_DIR}/scripts/...`).
- Mantener SKILL.md por debajo de 500 líneas.

Docs: plugins/create, plugins/components, plugins/manifest-reference, sub-agents, hooks, hooks-guide, skills, plugin-evals (todas en code.claude.com/docs/en/).

---

## 4. Lo que quedó pendiente de investigar

Cubierto en 3.9 y 3.10: normas de expertos, BMAD, Spec Kit, EARS, docs de Claude Code y `write-prd`.

Sigue pendiente (no bloquea el diseño):
- Leer los SKILL.md de los otros skills de PRD de la sección 3.7.
- Comentarios de usuarios en Reddit / Hacker News.
- Fuentes primarias de Lenny Rachitsky (paywall), Amazon PR/FAQ (libro) y docs oficiales de BMAD.

---

## 5. Propuestas de Claude (todavía no aprobadas por la usuaria)

1. **El determinismo viene de código, no de prompts.** Scripts validan estructura y checklist del PRD; los subagentes revisores juzgan solo lo que requiere criterio.
2. **Identificadores trazables desde el PRD** (REQ → pantalla → ADR → historia → código). Es lo que permite que un cambio no obligue a empezar de cero; hay que diseñarlo ahora.
3. **Tamaño del proceso según el trabajo**: el benchmark y las críticas apuntan a que el peso es el riesgo principal.
4. **Reutilizar** partes de los skills ya instalados en lugar de reescribirlas.
5. Historias en dos niveles: en el PRD a nivel producto; en la fase 4 refinadas con UI y decisiones técnicas.

---

## 6. Dónde quedamos

**Decisión (2026-11-16): solo Claude Code para empezar.** Se usan hooks y subagentes nativos. La plantilla, el checklist y los scripts de validación se guardan como archivos sueltos, para poder llevarlos a otras herramientas más adelante si hace falta.

**Decisión (2026-11-16): enfoque C, proporcional.** Núcleo fijo: entrada → preguntas → redactor → script validador como puerta obligatoria. Dos modos: ligero (un revisor) y completo (3 revisores por riesgo en paralelo + juez final). El plugin propone el modo y la usuaria decide. Se construye primero el núcleo con el modo ligero.

**Requisito añadido por la usuaria: el PRD debe incluir los KPI esperados.** Propuesta de Claude, aún sin aprobar: cada KPI con ID (`KPI-001`), formato `métrica: línea base → objetivo para fecha`, ligado a un objetivo, y validado por el script.

**Esqueleto de la plantilla aprobado (2026-11-16):**
0. Encabezado · 1. Resumen · 2. Problema y contexto · 3. Usuarios y propuesta de valor (`SEG-001`, JTBD de 6 partes) · 4. Objetivos y KPI esperados con métricas de guarda (`OBJ-001`, `KPI-001`) · 5. Alcance y no-objetivos (`NG-001`) · 6. Historias de usuario con prioridad y Given/When/Then (`US-001`) · 7. Requisitos funcionales EARS y no funcionales (`FR-001`, `NFR-001`) · 8. Supuestos, riesgos y preguntas abiertas por los cuatro riesgos de Cagan (`SUP-001`) · 9. Lanzamiento.
Obligatorias: 0 a 8 (en la 7, solo los funcionales). Opcionales: 9 y los no funcionales. Sin sección de solución técnica ni de pantallas: son las fases 2 y 3. Los IDs se encadenan (requisito → historia → segmento y objetivo) y el script lo comprueba.

**Detalle aprobado de las secciones 0 a 2 (2026-11-16):**
- **0 Encabezado:** frontmatter YAML con `titulo`, `autora`, `fecha`, `estado` (borrador | en-revision | aprobado), `modo` (ligero | completo), `version`, `entrada` (idea | archivos | prd-existente | link). La fase de UI solo arranca con `estado: aprobado`; `version` sube con cada cambio tras aprobar.
- **1 Resumen:** qué, para quién y por qué ahora; máximo 60 palabras, sin viñetas; se escribe al final.
- **2 Problema y contexto:** subsecciones fijas Problema, Evidencia (con fuente, o "Sin evidencia todavía" + supuesto en la 8) y Por qué ahora. No se habla de la solución. "Cómo se resuelve hoy" va en la sección 3.
- Reparto: el script comprueba estructura, valores y longitud; el revisor juzga contenido (que el problema no esconda una solución, que la evidencia tenga fuente).

**Detalle aprobado de las secciones 3 y 4 (2026-11-16):**
- **3 Usuarios y propuesta de valor:** un bloque `### SEG-001 — nombre` por segmento, definido por problema y no por demografía; de 1 a 3 segmentos. Seis partes fijas: Quién, Para qué, Cómo lo hace hoy, Cómo lo resolvemos (1 o 2 frases), Qué cambia, Alternativas. Cierra con una propuesta de valor de 1 o 2 frases.
- **4 Objetivos y KPI esperados:** de 1 a 3 objetivos `### OBJ-001`, cada uno con "Por qué importa", los `SEG` a los que sirve y una tabla de 1 a 3 KPI con columnas ID, KPI, Línea base, Objetivo, Plazo (relativo al lanzamiento) y Cómo se mide. Sin línea base → `sin dato` + supuesto en la 8. Al menos una métrica de guarda (`GUA-001`, con límite). El KPI mide un resultado, no una entrega, y debe medir lo que promete "Qué cambia".
- Reparto: el script comprueba cantidades, columnas llenas, referencias a IDs existentes y que todo `sin dato` tenga supuesto; el revisor juzga que el segmento sea por problema, que el KPI sea de resultado y coherente con la propuesta de valor, y que objetivo y plazo sean razonables.

**Detalle aprobado de las secciones 5 y 6 (2026-11-16):**
- **5 Alcance:** lista "Dentro de la primera versión" (una línea por capacidad) y tabla de no-objetivos (`NG-001`, Qué queda fuera, Por qué). Mínimo un no-objetivo, que debe ser algo que alguien esperaría razonablemente.
- **6 Historias de usuario:** `### US-001 — Título (P1)`, formato "Como… quiero… para…", línea `Segmento: SEG-xxx · Objetivo: OBJ-xxx`, "Por qué esta prioridad" y criterios `CA-1`, `CA-2`… en español con `Dado que… cuando… entonces…`. P1 = necesaria para que la primera versión sirva; al menos una P1. Cada P1 tiene 2 o más criterios, uno de ellos para el caso que sale mal, y se puede probar sola. Nivel de producto, sin interfaz (se refinan en la fase 4). Con más de 10 historias, el plugin propone dividir en fases.
- Reparto: el script comprueba formato, prioridades, referencias a `SEG`/`OBJ` existentes, que cada objetivo y segmento tenga historia, y la forma de los criterios; el revisor juzga calidad de los no-objetivos, contradicciones historia/no-objetivo, que las P1 sean independientes y tengan caso de error, ausencia de interfaz e INVEST.

**Detalle aprobado de las secciones 7 a 9 (2026-11-16). La plantilla queda completa.**
- **7 Requisitos:** tabla de funcionales (`FR-001`, Requisito, Historia) en EARS en español con palabras fijas: `Cuando` (evento), `Mientras` (estado), `Si… entonces` (no deseado), `Donde` (opcional), siempre con `el sistema debe`. Un comportamiento por requisito, sin tecnología, sin repetir criterios de aceptación (el criterio es lo que ve la usuaria; el requisito, lo que hace el sistema). No funcionales opcionales (`NFR-001`, Categoría: rendimiento | seguridad | privacidad | accesibilidad | disponibilidad, con umbral numérico).
- **8 Supuestos, riesgos y preguntas abiertas:** tabla `SUP-001` con Riesgo (valor | usabilidad | factibilidad | viabilidad), Supuesto, Cómo se valida (obligatorio) y Afecta a (IDs). Lo que falta se marca en el texto como `[POR ACLARAR: …]`; un PRD no pasa a `aprobado` con marcas pendientes: se responden o se convierten en supuestos.
- **9 Lanzamiento (opcional):** fases posteriores, plazos relativos y dependencias. No repite la sección 5.
- Reparto: el script comprueba forma EARS, referencias a IDs, categorías y riesgos válidos, y ausencia de `[POR ACLARAR]` en estado `aprobado`; el revisor juzga duplicación con criterios, tecnología, un comportamiento por requisito, umbrales medibles y supuestos que faltan.

**Flujo general aprobado (2026-11-16):** entrada → preguntas → modo → redacción (puerta: script) → revisión (máximo 2 rondas) → aprobación de la usuaria (puerta: script estricto).

**Documento de diseño escrito:** `docs/design/2026-11-16-plugin-prd-diseno.md`. Está en borrador: su sección 9 lista lo que Claude propuso y la usuaria aún no confirmó.

**Siguiente paso:** que la usuaria revise y apruebe el documento de diseño. Después, planificar la construcción; nada se construye antes. Después, el documento de diseño; nada se construye hasta aprobarlo.

Pregunta original (ya respondida):

> ¿black-queen es solo para ti en Claude Code, o también para un equipo u otras herramientas (Codex, Cursor)?
>
> - **Solo Claude Code**: hooks y subagentes nativos, el control más fuerte. Recomendación de Claude para empezar.
> - **Portable**: markdown y scripts genéricos, menos control automático.

Siguientes pasos tras la respuesta: completar la investigación pendiente (sección 4), presentar 2–3 enfoques para el plugin de PRD, escribir el documento de diseño, aprobarlo y recién entonces planificar la construcción.

---

## 7. Fuentes

- Trendshift: https://trendshift.io/ · https://trendshift.io/weekly · https://trendshift.io/monthly · https://trendshift.io/yearly · https://trendshift.io/topics/ai-skills
- Benchmark Uvik: https://uvik.net/blog/spec-driven-development-benchmark/
- Alibaba AMAP, harness + SDD: https://www.alibabacloud.com/blog/farewell-to-vibe-coding-the-evolution-and-practice-of-team-level-ai-development-powered-by-harness-governance-and-sdd_603448
- Qoder Spec-Driven Mode: https://help.aliyun.com/en/lingma/qoder-cn/user-guide/lingma-quest-spec
- Qoder docs: https://docs.qoder.com/user-guide/quest/overview.md
- Kiro specs (AWS Builder Center): https://builder.aws.com/content/3DWagLjqsjIIIJ9evVne8P4ZbD6/kiro-specs-stop-improvising-and-start-planning-features-with-ai
- Kiro specs explicado: https://codemyspec.com/blog/kiro-specs-explained
- mattpocock/skills: https://github.com/mattpocock/skills
- github/spec-kit: https://github.com/github/spec-kit
- BMAD-METHOD: https://github.com/bmad-code-org/BMAD-METHOD
- Marc Brooker, waterfall vs spec: https://brooker.co.za/blog/2026/04/09/waterfall-vs-spec
- Why SDD fails: https://dev.to/casamia918/why-spec-driven-development-fails-and-what-we-can-learn-from-it-2pec
- SDD no es waterfall, pero termina ahí: https://dev.to/pacheco/spec-driven-development-isnt-waterfall-but-it-keeps-ending-up-there-4eei
- Thoughtworks Radar, OpenSpec: https://www.thoughtworks.com/en-es/radar/tools/openspec
- Spec Kit vs BMAD vs OpenSpec: https://dev.to/willtorber/spec-kit-vs-bmad-vs-openspec-choosing-an-sdd-framework-in-2026-d3j
- Anthropic, Building effective agents: https://www.anthropic.com/research/building-effective-agents
- founder-skills prd-generator: https://claudemarketplaces.com/skills/ognjengt/founder-skills/prd-generator
- PRD para ingenieros: https://plane.so/blog/how-to-write-a-prd-that-engineers-actually-read
