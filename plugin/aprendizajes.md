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

## 2026-12-05 · el juez no ve el prompt

- **Síntoma:** en `idea-texto`, `sin-datos-inventados` falló 3 de 3 votos aunque el PRD solo tenía datos de la usuaria, `[POR ACLARAR]`, `sin dato` y supuestos.
- **Causa:** la rúbrica pedía comparar con "el prompt", pero el juez `llm` solo recibe el archivo de `focus`; sin la referencia, cualquier frase parecía inventada. Lo mismo pasaba en `datos-faltantes` y `archivos`.
  Tras arreglar eso volvió a fallar: la rúbrica terminaba en «¿Presenta…? Pasa solo si la respuesta es no», una doble negación que el juez confunde, y no excluía el encabezado (la fecha).
- **Solución:** cada rúbrica `llm` lista los datos que dio la usuaria, dice qué no cuenta como dato (encabezado, IDs, marcas, supuestos) y termina con dos líneas positivas: `PASA si …` y `FALLA si …`.
- **Archivos:** `plugin/evals/*/graders/*.md` (las 5 rúbricas `llm`), `tests/unit/test_evals.py`.
- **Caso de regresión:** `tests/unit/test_evals.py::test_rubricas_llm_no_citan_lo_que_el_juez_no_ve` y `::test_rubricas_llm_dicen_cuando_pasa_y_cuando_falla` (pruebas de estructura sin costo).
