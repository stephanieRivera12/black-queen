# Aprendizajes

Registro de fallas reales vistas en sesiones con el plugin. Cada entrada genera un caso en `plugin/evals/regresiones/` que la cita.

Formato de cada entrada (la más reciente arriba):

```markdown
## AAAA-MM-DD · título corto

- **Síntoma:** qué se vio fallar.
- **Causa:** por qué pasó.
- **Solución:** qué se cambió.
- **Archivos:** rutas tocadas.
- **Caso de regresión:** `plugin/evals/regresiones/<nombre>/`
```

## 2026-12-08 · grader de Discovery daba por hecho que un rubro raro no trae nada

- **Síntoma:** en `discovery-sin-datos`, el grader que prohibía hallazgos nuevos en el brief falló en cada corrida: la web real halló alternativas con fecha (relojes de ajedrez) y quejas sobre ellas, y con "apruebo todos" entraron al brief (competencia en la sección 11, quejas en la 2).
- **Causa:** el grader suponía que un rubro inventado no devuelve nada. Con web real eso no se puede afirmar: la spec (§5.6) manda esos hallazgos a las secciones 2 y 11, y llegan legítimamente. Un caso con web real no puede exigir "ningún `B-NNN` nuevo".
- **Solución:** `fuentes-con-fecha` comprueba lo que sí es invariante: toda línea con `B-NNN` y URL lleva `(AAAA)`, `(AAAA-MM)` o `(AAAA-MM-DD)` justo después (nada sin fuente ni fecha). `mercado-sin-datos` sigue exigiendo viñetas en `## Sin datos públicos`. Los `tool_used` con `max` llevan `min` explícito (sin él vale 1 y `max: 0` queda 1..0).
- **Archivos:** `plugin/evals/discovery-sin-datos/graders/fuentes-con-fecha.md`, `tests/unit/test_evals.py`.
- **Caso de regresión:** `plugin/evals/discovery-sin-datos/`

## 2026-12-05 · juez llm sobre un PRD largo

- **Síntoma:** en `archivos`, `datos-de-las-notas` falló 3 de 3 votos aunque el PRD no inventaba nada (la única cifra, "40 autos por semana", la dio la usuaria). La herramienta avisó: "llm judges are noisy on long inputs".
- **Causa:** el juez `llm` es poco fiable con un archivo de ~8000 caracteres; el fallo estaba en el grader, no en el plugin.
- **Solución:** se reemplazó por dos graders `regex`: `cifra-de-las-notas` (el PRD lleva "40 autos por semana") y `sin-cifras-inventadas` (ninguna cifra con unidad distinta de "40 autos"). Usa `contains` con un lookahead negativo, sin `\A` ni lookbehind para que valga también en JS. Los IDs, versiones y fechas no llevan unidad y no disparan.
- **Archivos:** `plugin/evals/archivos/graders/`, `tests/unit/test_evals.py`.
- **Caso de regresión:** `tests/unit/test_evals.py::TestGradersDeArchivos` (pruebas sin costo).

## 2026-12-05 · el juez no ve el prompt

- **Síntoma:** en `idea-texto`, `sin-datos-inventados` falló 3 de 3 votos aunque el PRD solo tenía datos de la usuaria, `[POR ACLARAR]`, `sin dato` y supuestos.
- **Causa:** la rúbrica pedía comparar con "el prompt", pero el juez `llm` solo recibe el archivo de `focus`; sin la referencia, cualquier frase parecía inventada. Lo mismo pasaba en `datos-faltantes` y `archivos`.
  Tras arreglar eso volvió a fallar: la rúbrica terminaba en «¿Presenta…? Pasa solo si la respuesta es no», una doble negación que el juez confunde, y no excluía el encabezado (la fecha).
- **Solución:** cada rúbrica `llm` lista los datos que dio la usuaria, dice qué no cuenta como dato (encabezado, IDs, marcas, supuestos) y termina con dos líneas positivas: `PASA si …` y `FALLA si …`.
- **Archivos:** `plugin/evals/*/graders/*.md` (las 5 rúbricas `llm`), `tests/unit/test_evals.py`.
- **Caso de regresión:** `tests/unit/test_evals.py::test_rubricas_llm_no_citan_lo_que_el_juez_no_ve` y `::test_rubricas_llm_dicen_cuando_pasa_y_cuando_falla` (pruebas de estructura sin costo).

## 2026-12-11 · las evals de UX no ven las dependencias

- **Síntoma:** `ux-desde-prd`, `ux-spec-pequeno`, `ux-brownfield`, `ux-sin-referencias` y `ux-instruccion-en-referencia` paraban en el paso 1 del skill ("faltan dependencias"), aunque `ui-ux-pro-max` e `impeccable` estaban instalados.
- **Causa:** cada corrida de `claude plugin eval` está aislada: no carga los plugins instalados ni resuelve `dependencies`. El campo `plugins:` del caso solo acepta carpetas dentro del plugin bajo prueba.
- **Solución:** antes de correr esas evals se copian los plugins instalados a `plugin/.dependencias-eval/` (ignorada por git) y cada caso los carga con `plugins: ["../..", "../../.dependencias-eval/impeccable", "../../.dependencias-eval/ui-ux-pro-max"]`. Llevan `timeout_seconds: 1500`, porque el flujo completo pasa de los 300 s por defecto.
  ```
  mkdir -p plugin/.dependencias-eval
  cp -R ~/.claude/plugins/cache/impeccable/impeccable/<versión> plugin/.dependencias-eval/impeccable
  cp -R ~/.claude/plugins/cache/ui-ux-pro-max-skill/ui-ux-pro-max/<versión> plugin/.dependencias-eval/ui-ux-pro-max
  ```
- **Aviso:** sin las copias locales de `plugin/.dependencias-eval/`, esas evals vuelven a parar en el paso 1 del skill; recréalas con los comandos de arriba.
- **Archivos:** `plugin/evals/ux-*/prompt.md`, `.gitignore`, `tests/e2e/test_sin_datos_personales.py`.
