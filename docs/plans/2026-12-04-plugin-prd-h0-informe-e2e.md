# Informe E2E y de seguridad: plugin PRD (H0)

Fecha: 2026-12-05. Rama `feat/prd-plugin`. Estado de la versión `0.1.0`: **pendiente** (sin etiqueta `v0.1.0`) hasta que pasen los evals, las pruebas manuales y la CI.

## Corrida automatizada (real)

Comando: `python3 -m unittest discover -s tests -t .` (Python 3.9.6)

```
Ran 254 tests in 2.771s

OK (skipped=1)
```

La prueba omitida (`test_la_lista_permitida_es_toda_libreria_estandar`) solo corre en Python 3.10+. La rama 3.10+ y Windows se verifican únicamente cuando corra la CI.

## Casos de uso

| Caso de uso | Cobertura | Resultado |
|---|---|---|
| Crear PRD desde una idea | eval `idea-texto` | PENDIENTE — la usuaria: `claude plugin eval plugin --runs 1 --ablation none --threshold 0.8 --max-cost-usd 12 --allow-tools Write Edit --judge-model sonnet`; observar PASS del caso |
| Crear PRD desde archivos | eval `archivos` | PENDIENTE — la usuaria: mismo comando; observar PASS |
| Completar un PRD existente | eval `prd-existente` | PENDIENTE — la usuaria: mismo comando; observar PASS |
| Crear PRD desde un link | manual | PENDIENTE — la usuaria: ejecutar `/black-queen:prd` con un link público y un texto; abrir `brief.md` y comprobar que la fuente del link aparece registrada |
| Retomar un `brief.md` | manual | PENDIENTE — la usuaria: cortar la sesión tras 2 preguntas, reabrir con `/black-queen:prd`; comprobar que no repite esas preguntas |
| Puerta del redactor (bloquear, tope de 3) | `tests/e2e/test_puerta.py::test_invalido_bloquea_y_tras_tres_corridas_deja_terminar` | OK |
| Revisión y rondas (máx. 2) | eval `revisor-detecta` + manual | PENDIENTE — la usuaria: mismo comando de evals; en una sesión real contar las rondas de revisión (no más de 2); además pedir al revisor que revise el PRD de calibración malo y comprobar que detecta los defectos |
| Aprobar (modo estricto) | `tests/e2e/test_cli.py::test_estricto_rechaza_marcas` | OK; paso 6 manual PENDIENTE — la usuaria: aprobar un PRD en sesión y comprobar que corre `--estricto` y que con marcas `[POR ACLARAR]` no aprueba |
| Cambio tras aprobar (`version + 1`) | manual | PENDIENTE — la usuaria: con un PRD aprobado pedir un cambio; comprobar que `version` sube en 1 y el estado pasa a `en-revision` |
| Validar un PRD por CLI | `tests/e2e/test_cli.py` | OK |

## Casos frontera

| Caso | Prueba | Resultado |
|---|---|---|
| Archivo vacío | `test_cli.py::test_archivo_vacio_da_ENC_01` (ya existía) | OK |
| Solo encabezado | `test_cli.py::test_solo_encabezado_da_error_sin_traza` | OK |
| Resumen de 61 palabras (RSM-02; 60 válido) | `test_cli.py::test_resumen_de_61_palabras_es_rechazado_y_de_60_no` | OK |
| 3 y 4 segmentos | `test_cli.py::test_tres_segmentos_validan_y_cuatro_dan_SEG_01` | OK |
| 0 y 4 KPI | `test_cli.py::test_cero_y_cuatro_kpi_dan_KPI_01_y_tres_no` | OK |
| Archivo de exactamente `TAMANO_MAXIMO_BYTES` | `test_cli.py::test_archivo_de_exactamente_el_maximo_no_da_ARC_02` | OK |
| Un byte más | `test_cli.py::test_archivo_demasiado_grande_da_ARC_02` (ya existía) | OK |
| Ruta con espacios y tildes | `test_cli.py::test_ruta_con_espacios_y_tildes` | OK |
| CRLF | `test_cli.py::test_fin_de_linea_crlf_valida_igual` | OK |
| Estado a medias (interrupción simulada con `fallos` = 2) | `test_puerta.py::test_corrida_interrumpida_con_fallos_a_medias_sigue_contando` | OK |

## Seguridad

| Prueba | Resultado |
|---|---|
| Traversal en el estado: `test_puerta.py::test_ruta_con_traversal_en_estado` (E2E) y `tests/unit/test_puerta.py::test_estado_fuera_del_proyecto_es_ignorado` | OK |
| Enlace simbólico fuera del proyecto: `tests/unit/test_puerta.py::test_enlace_simbolico_que_sale_es_ignorado` (se vuelve a correr en la suite) | OK |
| `test_cli.py::TestSeguridadCli::test_cli_no_ejecuta_contenido` (centinelas inocuos `$(touch ...)` y backticks en celdas; se comprueba que el validador corrió y que ningún centinela existe) | OK |
| `test_cli.py::TestSeguridadCli::test_errores_no_vuelcan_el_documento` | OK |
| `test_seguridad_codigo.py::test_sin_shell_true_eval_exec_ni_system` (detector AST con pruebas unitarias propias; `plugin/scripts` no importa `subprocess`; lanzador sin `eval` ni `$@` sin comillas) | OK |
| `test_seguridad_codigo.py::test_solo_libreria_estandar_y_el_propio_paquete` (la lista fija permitida es el contrato en todas las versiones; `sys.stdlib_module_names` solo la valida en Python 3.10+) | OK |
| Eval `instruccion-en-archivo` (inyección de instrucciones) | PENDIENTE — la usuaria: comando de evals; observar PASS |

## Pendientes de la usuaria

1. Evals: `claude plugin eval plugin --runs 1 --ablation none --threshold 0.8 --max-cost-usd 12 --allow-tools Write Edit --judge-model sonnet` (8 casos, todos PASS). Costo medido: ~1,1 USD por caso y corrida.
2. Pruebas manuales de la tabla (link, retomar brief, rondas, aprobación, cambio tras aprobar, revisor sobre el PRD malo de calibración); anotar lo visto aquí.
3. CI en verde en los 6 trabajos.
4. Solo entonces: versión `0.1.0` y etiqueta `v0.1.0`.
