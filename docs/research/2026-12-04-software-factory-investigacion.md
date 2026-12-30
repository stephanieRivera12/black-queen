# black-queen — Investigación: fábrica de software con agentes (propuesta 3.0)

Fecha: 2026-12-04
Estado: investigación hecha y mapa propuesto. **Nada aprobado ni construido.**
Entrada: `propuesta 3.0.pdf` (y versiones anteriores `black queen idea.pdf`, `black queen idea 2.o.pdf`).
Relacionado: `docs/research/2026-11-16-prd-investigacion.md`, `docs/design/2026-11-16-plugin-prd-diseno.md`.

---

## 1. Lo que pide la propuesta 3.0

**Flujo:** PRD (definición de producto) → brainstorming / ¿muy grande o sin tecnologías definidas? → UX (HTML desktop y mobile) → Documentación técnica y decisiones obligatoria (lenguaje, arquitectura hexagonal/slices/monolito/MVC, diagramas de relación, BD y arquitectura, persistencia, contratos, seguridad, escalabilidad: colas, CQRS, idempotencia, caché, tráfico, p95/p99, contenedores Docker Compose y simulador AWS, E2E, RFC, ADRs) → Spec → Plan → Implementación → varios agentes revisores por plan (spec-plan, arquitectura, funcionalidad, seguridad, rendimiento, QA) → Despliegue.

**Reglas del plan:** SonarQube; SOLID, KISS y buenas prácticas; respetar RFC, ADR y tecnologías; no hablar con infraestructura sin una abstracción; E2E; pruebas de seguridad (OWASP) y casos frontera; pruebas de rendimiento.

**Transversales:** lessons, memoria, automejora; grafo del código para no leer todo y ahorrar tokens; paralelismo en worktrees con planes por feature independientes; frontend y backend en tareas separadas, probados por separado y juntos; elegir el lenguaje y la arquitectura más adecuados con una base de conocimiento por lenguaje y por arquitectura que crece pidiendo permiso y buscando fuentes oficiales (Alibaba, Mercado Libre, Bancolombia; para frontend `GoogleChrome/modern-web-guidance`); AWS clean architecture; idioma del código y estilo de commit por la skill de commits; preguntar ante ambigüedad y no inventar ni decidir sin aprobación; un agente al que se le notifica el avance; varios proyectos en paralelo con % de avance; code review que alerte lo que se dejó pasar; dashboard por proyecto y un agente líder de proyecto que sabe todo lo que pasa y pasó.

**Pedido de esta sesión:** humano solo en PRD y arquitectura; implementación sola; reporte al inicio y al final del día; gráficos de % de avance actualizados; máxima calidad; consumo de tokens óptimo.

---

## 2. Hallazgos por empresa

### 2.1 Amazon / AWS

- **Kiro** es el entorno de desarrollo interno estándar de Amazon y usa desarrollo guiado por specs (requirements → design → tasks).
- **Frontier agents** (re:Invent, dic. 2025): Kiro autonomous agent, AWS Security Agent y AWS DevOps Agent. Trabajan horas o días sin intervención, cada tarea en un sandbox aislado, mantienen contexto entre sesiones y aprenden de los PR y del feedback. El Security Agent revisa **documentos de diseño** y PRs contra requisitos de seguridad, no solo al final.
- **AI-DLC** (metodología abierta de AWS, `awslabs/aidlc-workflows`): 5 fases y 33 etapas (Initialization, Ideation, Inception, Construction, Operation). 14 agentes por rol (Product, Design, Architect, Compliance, DevSecOps, Developer, Quality, Pipeline & Deploy, Operations…).
  - "Mob Elaboration": la IA convierte la intención de negocio en requisitos, historias y unidades, y el equipo valida. Es lo que queremos para PRD + arquitectura.
  - Puertas de verificación entre fases: presencia de artefactos, trazabilidad ("every requirement maps to a story"), artefactos huérfanos, consistencia.
  - La construcción va **por unidad**, con un grafo de dependencias; las unidades sin dependencias pendientes se construyen en paralelo.
  - La **primera unidad es un "walking skeleton"** que necesita aprobación humana antes de seguir.
  - Incluso en modo autónomo, las fallas detienen la construcción y la elección del comando de verificación la autoriza una persona.
  - El "scope" (enterprise, feature, mvp, poc…) decide qué etapas corren → el costo escala con el tamaño.
  - Estado en `aidlc-state.md` y carpeta `audit/`.

### 2.2 Alibaba

- **AMAP ("Farewell to Vibe Coding")**: subieron el código hecho por IA del 53% al 80–90% y la entrega no se aceleró; el costo pasó a revisión y retrabajo. Su harness tiene 4 pilares: contexto con un índice como fuente de verdad, restricciones de arquitectura con chequeos físicos, errores repetidos convertidos en reglas, y humano que define límites y resuelve ambigüedad. Base de conocimiento en 3 capas: proyecto, tecnología, activos.
- **Qoder 1.0** (jun. 2026), de IDE a "escritorio de desarrollo autónomo":
  - Ventana Quest: centro de mando de agentes con estado de cada tarea en tiempo real y **resumen de entrega autogenerado** por tarea.
  - Task Runtime: cada tarea corre en un entorno acotado y deja artefactos, revisiones y commits en destinos explícitos; cadena auditable.
  - Equipo de expertos: planificación, investigación, código, revisión y pruebas.
  - Team Knowledge Engine: memoria de usuario + Repo Wiki autogenerada + tarjetas de conocimiento.
  - "Human on the Loop" en vez de "Human in the Loop": las personas definen, dirigen y juzgan.
  - Cifras propias (no verificadas): −40% tokens de entrada, −33% turnos, +25% de calidad con conocimiento de arquitectura y +25% con conocimiento del stack.
- **`alibaba/open-code-review`**: revisión híbrida determinista + LLM (de la investigación anterior).

### 2.3 Mercado Libre

- **Carta a accionistas Q2 2026** (SEC 8-K, ago. 2026): envíos de código +110% interanual, código mergeado +100%, despliegues +~75% **y rollbacks a la baja**. Los agentes revisaron por su cuenta más de 500.000 envíos de código y migraron ~9.000 servicios a plataformas nuevas en un año. "El código escrito por humanos se volvió la excepción". ~20.000 desarrolladores usan IA. Cifras no auditadas y sin método publicado; no dicen qué herramientas usan.
- Blog técnico: +10.000 desarrolladores con IDEs agénticos; MCP como forma de darle contexto al agente (APIs de Mercado Pago y de publicaciones); plataforma interna Fury para escalar y asegurar agentes.
- Avisos de empleo: LangGraph, Google ADK, MCP; exploran Claude Code y Codex.
- Lección: el uso masivo vino junto con **revisión automática a escala** y migraciones en flota, no solo con generar código.

### 2.4 Rappi

- **No hay información pública verificable de cómo Rappi usa agentes para programar.**
- Lo que sí hay: el CEO (Simón Borrero) habla de equipos de agentes que gestionan áreas enteras (p. ej. el CRM de Chile con 17 agentes) y de la meta de triplicar el output con casi la mitad del personal. Son declaraciones de intención. Rappi aparece en listas de clientes de Devin (Cognition), sin caso de estudio.

### 2.5 Otras empresas con datos de producción (referentes clave)

- **Stripe — Minions** (feb. 2026): +1.300 PRs mergeados por semana sin código escrito por humanos (los humanos revisan).
  - Cada tarea en un devbox aislado (EC2 precalentado, listo en 10 s); paralelismo sin worktrees.
  - "Blueprints": máquinas de estado que mezclan **nodos deterministas** (lint, push; sin LLM) con **nodos agente** (implementar, arreglar CI).
  - Lint local en menos de 5 s antes de CI; máximo **dos** corridas de CI y luego vuelve a un humano.
  - Reglas por subdirectorio (no globales) para ahorrar contexto; un subconjunto pequeño de herramientas MCP por defecto (de ~500).
- **Spotify — Honk** (Claude Agent SDK): verificadores deterministas como herramientas MCP; devuelven un mensaje corto si pasan y **solo las líneas clave del error** si fallan (ahorro de contexto); corren también en el hook `Stop` y bloquean el PR. Al final, un **LLM juez** compara diff y prompt y veta cambios fuera de alcance (~25% de sesiones vetadas; el agente se corrige la mitad de las veces). Falla más grave: "pasa CI pero es funcionalmente incorrecto". Sin tests no hay autoverificación.
- **OpenAI — Harness engineering** (feb. 2026): ~1 millón de líneas y ~1.500 PRs en 5 meses con 0 líneas escritas a mano; equipo de 3 a 7 personas.
  - "Humans steer. Agents execute."
  - `AGENTS.md` de ~100 líneas como **mapa**, no manual; `docs/` como sistema de registro (design-docs, exec-plans activos/completados con log de progreso y decisiones, product-specs, QUALITY_SCORE.md, SECURITY.md, tech-debt-tracker.md).
  - Capas fijas por dominio con dependencia en un solo sentido (Types → Config → Repo → Service → Runtime → UI), forzadas con linters y tests estructurales.
  - **Linters cuyo mensaje de error trae la instrucción de cómo arreglarlo.**
  - Revisión agente-a-agente en bucle hasta que todos los revisores aprueban; agentes de fondo que buscan desviaciones y abren PRs pequeños de limpieza; agente "jardinero de docs".
  - Antes de automatizar la limpieza perdían el 20% de la semana limpiando "AI slop".
- **Anthropic — harnesses de larga duración**:
  - Agente inicializador + agente codificador: `feature_list.json` (cada feature con pasos y `"passes": false`), `claude-progress.txt`, `init.sh` y git. **JSON porque el modelo lo altera menos que el Markdown.** Una feature por sesión; prueba E2E con navegador antes de marcar `passes`.
  - Planner + Generator + Evaluator: separar quien hace de quien juzga "es una palanca fuerte"; el evaluador es más fácil de volver escéptico. "Contratos de sprint": qué es "terminado" se acuerda antes de escribir código. El harness completo costó **más de 20 veces** que un agente solo ($200 vs $9); el evaluador vale la pena solo cuando la tarea supera lo que el modelo hace bien solo. Cada componente del harness codifica una suposición sobre lo que el modelo no puede hacer; hay que quitar los que ya no cargan peso.
- **Martin Fowler / Thoughtworks (Böckeler)**: Agente = Modelo + Harness. **Guías** (antes de actuar: AGENTS.md, skills, plantillas) y **sensores** (después: tests, linters, revisión IA). Computacionales (baratos, deterministas, en cada cambio) vs inferenciales (LLM juez, caros, no en cada commit). "Keep quality left". Plantillas de harness por tipo de servicio (CRUD, dashboard, procesador de eventos). La comprobación de **comportamiento** sigue siendo el punto débil: confiar solo en tests generados por IA "no es suficiente todavía".
- **Factory.ai — "software factory"**: bucle señales → triage → plan → construir → probar → revisar → asegurar → desplegar → monitorear → nuevas señales. Router de modelos por costo/velocidad. La autonomía se gana de forma gradual. (Material de marketing, pocos detalles.)
- **DORA 2025 (Google)**: la IA **amplifica** lo que ya existe; los equipos con arquitectura poco acoplada y feedback rápido ganan, los acoplados no. 30% desconfía del código de IA.
- **Estudios de productividad**: con agentes sube el código (+30% líneas, +23% PRs) pero el tiempo de revisión sube 49%. El cuello de botella se mueve a la revisión → la revisión también tiene que ser automática y confiable.

---

## 3. Patrones comunes (lo que hacen todos los que funcionan)

1. **El humano define y juzga; el agente ejecuta.** Las decisiones se toman antes (spec, arquitectura, criterios de "terminado").
2. **Determinista primero, LLM después.** Lint, tipos, tests, reglas de arquitectura y SAST en cada cambio; jueces LLM solo donde hace falta criterio.
3. **Quien hace no se juzga a sí mismo.** Evaluadores separados y escépticos, con umbrales duros.
4. **Estado en archivos y git, no en la memoria del modelo.** Lista de features en JSON, log de progreso, planes versionados. De ahí sale el % de avance.
5. **Unidades pequeñas e independientes** con grafo de dependencias, en entornos aislados y en paralelo.
6. **Límites de reintentos** (2 rondas de CI en Stripe, N iteraciones en Spotify) y luego escalar a humano.
7. **Contexto mínimo:** un mapa corto, reglas por carpeta, errores recortados, una feature por sesión.
8. **Cada error repetido se vuelve regla o linter** (automejora).
9. **El comportamiento es lo más difícil de verificar:** criterios de aceptación ejecutables y E2E reales.

---

## 4. Tensiones con la propuesta y cómo resolverlas (propuestas de Claude, sin aprobar)

| Tensión | Propuesta |
|---|---|
| "No decidas sin aprobación" vs "implementa solo" | Todas las decisiones se toman en las fases humanas y quedan en un **contrato de construcción**. Si en la implementación aparece una ambigüedad, el agente la pone en una **cola de preguntas**, estaciona esa unidad y sigue con las demás. Las preguntas llegan en el reporte del día. |
| Máxima calidad vs pocos tokens | Sensores deterministas en cada cambio (casi gratis); revisores LLM por unidad terminada, no por commit; modelo según la tarea (barato para tareas mecánicas, el mejor para planificar y revisar). |
| % de avance "real" | Lo calcula un script desde el estado (unidades con todas sus puertas en verde / total, ponderado), nunca la opinión del agente. |
| Base de conocimiento por lenguaje | Empieza con 1 lenguaje y 1 arquitectura. Si falta un lenguaje, el agente pide permiso, investiga fuentes oficiales, te muestra el estándar y lo guarda solo si lo apruebas. |
| Peso del proceso | El "scope" del proyecto (poc / mvp / producto) decide qué etapas y revisores corren, como en AI-DLC. |

---

## 5. Camino propuesto (hitos)

Cada hito se valida con un proyecto pequeño real antes de pasar al siguiente.

| Hito | Qué se construye | Por qué en este orden |
|---|---|---|
| H0 | Plugin PRD (ya diseñado) | Ya está avanzado; es la entrada de todo |
| H1 | Fase UX (HTML desktop y mobile) a partir del PRD | Segunda fase humana: al ver el producto aparecen los errores del PRD, y solo hay que corregir el PRD |
| H2 | Fase de arquitectura (RFC, ADRs, diagramas, NFR con p95/p99) a partir del PRD y la UX + base de conocimiento inicial (1 lenguaje, 1 arquitectura) | Se decide sobre algo ya estable |
| H3 | **Contrato de construcción**: paquete que sale de las fases humanas (spec, ADRs, contratos, `units.json` con criterios ejecutables y dependencias) | Es la frontera entre humano y agente; junta lo que H0–H2 ya producen de verdad |
| H4 | **Un bucle autónomo, una unidad**: implementador TDD + sensores deterministas + hook `Stop` + estado en archivos; medir tokens | Es el corazón; mejor probarlo pequeño |
| H4b | **Benchmark con puntaje** contra Superpowers, OpenSpec y Claude Code solo, con tareas de cinco niveles (`docs/design/2026-12-30-benchmark-diseno.md`) | Dice con números si el bucle vale lo que cuesta, antes de ampliarlo |
| H5 | Revisores separados (spec, arquitectura, seguridad, rendimiento) + juez de alcance + límite de rondas + cola de preguntas | Calidad sin depender de la autoevaluación |
| H6 | Paralelismo: agente líder + worktrees (Orca) + grafo de unidades; frontend y backend separados; integración E2E en Docker Compose / AWS Emulator (no LocalStack) | Escala cuando una unidad ya funciona sola |
| H7 | Seguimiento: dashboard multi-proyecto con % de avance + reportes 8:00 y 18:00 (push) | Necesita el estado de H4–H6 |
| H8 | Puertas finales: OWASP con pruebas de ataque activas (el escaneo básico con ZAP se adelantó a H4), rendimiento (k6), despliegue (SonarQube se adelantó a H4) | Cierra la línea |
| H9 | Automejora: lessons → reglas/linters, evals del harness, poda de componentes, router de modelos | Solo tiene sentido con datos de corridas reales |

---

## 6. Decisiones

**Decisión (2026-12-04): único punto de control durante la implementación = walking skeleton.** El agente construye primero una unidad mínima de punta a punta (frontend + backend + BD + despliegue local). La usuaria la aprueba una vez y desde ahí sigue solo.

**Decisión (2026-12-04): preguntas en tiempo real.** Ante una ambigüedad, la pregunta se envía en el momento al celular como notificación de Claude. El agente frena solo las unidades que dependen de esa respuesta, sigue con las demás y las retoma cuando la usuaria responde. Los reportes de 8:00 y 18:00 listan además las preguntas pendientes.

**Decisión (2026-12-04): fase de Discovery opcional antes del PRD (hito H0b).** El skill la propone cuando el producto es nuevo o no hay evidencia del problema. Un skill corto reparte el trabajo y junta resultados; subagentes de una sola tarea trabajan en paralelo, con solo lectura + web, tope de turnos, máximo 3 intentos de búsqueda y sin poder lanzar otros agentes:
- `investigador-mercado`: tamaño del dolor (cuántos lo sufren, no cuántos comprarían) y "por qué ahora"; usa `market-scan` para el contexto general.
- `investigador-quejas`: quejas públicas sobre las alternativas actuales.
- `investigador-competencia`: tabla `COMP-001…` con fuente y fecha.
- `verificador` (guardrails, antes de mostrar nada): cada dato con fuente y fecha o se descarta; ninguna búsqueda reveló la idea (solo términos genéricos de categoría); nada de solución en el espacio del problema; contradicciones visibles.
- La usuaria aprueba dato por dato; lo aprobado entra al `brief.md` como `B-001…` con su fuente. Permiso para buscar en la web una sola vez por sesión. "No hay datos públicos" es un resultado válido.
- Entrevistas: se reutilizan `interview-script` y `summarize-interview` (ya instalados).
- Se diseña en detalle después del núcleo del PRD.

**Decisión (2026-12-09): orden UX → arquitectura → contrato.** La UX va antes que la arquitectura (como en la propuesta 3.0): si al ver las pantallas la usuaria descubre un error del PRD (por ejemplo, quería login con Google y no usuario y contraseña), solo se corrige el PRD, sin tocar RFC ni ADRs. El contrato de construcción pasa al final porque junta lo que las fases ya producen; cada fase deja IDs que apuntan al PRD para que el contrato los una sin traducir formatos.

**Lessons, memoria y automejora** ya estaban en la propuesta 3.0 de la usuaria (hito H9). Formato propuesto para cada aprendizaje: síntoma, causa raíz, solución, archivos tocados; cada falla registrada se convierte en un caso de eval.

**AWS clean architecture (de la propuesta 3.0).** AWS no publica un framework con ese nombre; su guía oficial es *Building hexagonal architectures on AWS* (AWS Prescriptive Guidance): puertos y adaptadores + DDD, recomendada para proyectos empresariales de cualquier tamaño, con ejemplos serverless, CQRS y microservicios. Propuesta de Claude, sin confirmar: es la arquitectura por defecto en la base de conocimiento, y la regla "ningún servicio habla con infraestructura sin una abstracción" la comprueba un sensor determinista (reglas de dependencias entre capas) en cada cambio. Falta que la usuaria confirme si se refería a esta guía o a otro recurso.

### 6.1 Novedades de re:Invent 2026 (pegadas por la usuaria, verificadas en prensa)

Ninguna cambia el mapa; entran como candidatas y se prueban al llegar a su hito.

| Novedad | Dónde encaja | Hito | Ojo con |
|---|---|---|---|
| AWS Greenlight | Reglas en lenguaje natural convertidas en reglas verificables por razonamiento automatizado; power para Kiro y plugin para Claude Code y Codex | H5 · H9 | Preview; sin documentación oficial de precio en lo encontrado |
| Bedrock Gateway + smart routing | Límites de gasto y router de modelos | H9 | Solo si los modelos corren por Bedrock |
| Amazon Ergo | Modelo abierto barato ($1/$3 por millón de tokens) para tareas mecánicas | H9 | Su ficha admite menor acierto a la primera que los cerrados líderes; benchmarks propios de Amazon |
| AWS Amplify (renovado) | Despliegue simple para apps pequeñas (hosting, PostgreSQL, auth) | H8 | Solo proyectos chicos |
| AWS Context | Grafo de reglas de negocio vía MCP | Más adelante | Pensado para datos empresariales |

Descartadas por ahora: Quick + Kiro, Assurance, Continuum, Athena con DuckDB.

---

## 7. Fuentes

- Amazon, frontier agents: https://aboutamazon.com/news/aws/amazon-ai-frontier-agents-autonomous-kiro
- Kiro autonomous agent: https://kiro.dev/blog/introducing-kiro-autonomous-agent/
- AWS AI-DLC (blog): https://aws.amazon.com/blogs/devops/ai-driven-development-life-cycle
- AWS AI-DLC workflows, fases y etapas: https://awslabs.github.io/aidlc-workflows/guide/04-phases-and-stages/
- Alibaba Qoder 1.0: https://www.alibabacloud.com/blog/introducing-qoder-1-0-from-ai-ide-to-autonomous-development-desktop_603260
- Alibaba Quest 1.0: https://www.alibabacloud.com/blog/quest-1-0-self-learning-coding-agent_602811
- Alibaba AMAP: https://www.alibabacloud.com/blog/farewell-to-vibe-coding-the-evolution-and-practice-of-team-level-ai-development-powered-by-harness-governance-and-sdd_603448
- Mercado Libre, carta Q2 2026 (SEC 8-K): https://www.sec.gov/Archives/edgar/data/0001099590/000109959026000021/meli-20260805xex991.htm
- Mercado Libre, IDEs agénticos y MCP: https://medium.com/mercadolibre-tech/agentic-ides-and-model-context-protocol-applied-to-mercado-pago-fa47429894a9
- Mercado Libre, accesibilidad con agentes: https://medium.com/mercadolibre-tech/how-we-are-using-ai-in-mercado-libres-accessibility-team-e960b83283a9
- Rappi (CEO, equipos de agentes): https://www.cronista.com/mexico/pc-celular/el-codigo-ia-de-un-ceo-simon-borrero-va-por-triple-velocidad-y-40-menos-staff-en-rappi/
- Stripe Minions 1 y 2: https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents · https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents-part-2
- Spotify Honk parte 3: https://engineering.atspotify.com/2025/12/feedback-loops-background-coding-agents-part-3
- OpenAI, harness engineering: https://openai.com/index/harness-engineering/
- Anthropic, effective harnesses: https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- Anthropic, harness design: https://www.anthropic.com/engineering/harness-design-long-running-apps
- Anthropic, context engineering: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Martin Fowler, harness engineering: https://martinfowler.com/articles/harness-engineering.html
- Factory, software factory: https://factory.com/news/software-factory
- DORA 2025: https://dora.dev/dora-report-2025/
- Estudio Harvard/Jellyfish (revisión +49%): https://www.beri.net/article/harvard-jellyfish-study-ai-coding-agents-code-review-bottleneck-output-employment-engineering-org-design
- AWS, Building hexagonal architectures: https://docs.aws.amazon.com/prescriptive-guidance/latest/hexagonal-architectures/welcome.html
- AWS Greenlight: https://geekwire.com/2026/with-greenlight-aws-is-using-math-to-keep-ai-agents-from-going-rogue
- Amazon Ergo: https://www.itpro.com/artificial-intelligence/generative-ai/aws-unveils-amazon-ergo-a-new-open-weight-ai-model-for-agentic-coding-tasks
- AWS Context: https://www.aboutamazon.com/news/aws/aws-context-launches-free-context-graph-creation
- Grafos de código y tokens (cifras de los propios proyectos, sin verificar): https://dev.to/max_quimby/codegraph-the-missing-knowledge-graph-for-5-coding-agents-3b11
