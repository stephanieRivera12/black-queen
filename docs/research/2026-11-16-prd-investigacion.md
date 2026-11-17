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

---

## 4. Lo que quedó pendiente de investigar

- Normas de expertos con fuentes primarias: Marty Cagan, Lenny Rachitsky, PR/FAQ de Amazon (working backwards), INVEST, Teresa Torres.
- Plantilla y validación de PRD de BMAD (docs.bmad-method.org).
- Plantilla de spec de Spec Kit (marcadores `[NEEDS CLARIFICATION]`, `spec-driven.md`).
- Referencia oficial de patrones EARS.
- Documentación oficial de Claude Code sobre plugins, hooks, subagentes y `claude plugin eval`.
- Leer el SKILL.md de los skills de PRD de la sección 3.7 y el `write-prd` ya instalado.
- Comentarios de usuarios en Reddit / Hacker News.

---

## 5. Propuestas de Claude (todavía no aprobadas por la usuaria)

1. **El determinismo viene de código, no de prompts.** Scripts validan estructura y checklist del PRD; los subagentes revisores juzgan solo lo que requiere criterio.
2. **Identificadores trazables desde el PRD** (REQ → pantalla → ADR → historia → código). Es lo que permite que un cambio no obligue a empezar de cero; hay que diseñarlo ahora.
3. **Tamaño del proceso según el trabajo**: el benchmark y las críticas apuntan a que el peso es el riesgo principal.
4. **Reutilizar** partes de los skills ya instalados en lugar de reescribirlas.
5. Historias en dos niveles: en el PRD a nivel producto; en la fase 4 refinadas con UI y decisiones técnicas.

---

## 6. Dónde quedamos

Pregunta abierta, sin responder:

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
