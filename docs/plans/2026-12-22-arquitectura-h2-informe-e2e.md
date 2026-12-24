# Informe E2E y de seguridad: Arquitectura (H2)

Plan: `docs/plans/2026-12-22-arquitectura-h2.md`, Tarea 13. Los evals los corrió el controlador con `claude plugin eval`; las pruebas con `unittest`, el implementador.
Estado: completo. Lo que no se comprobó está en las secciones 1, 5 y 8.

## 1. Casos de uso

| Caso de uso del spec | Prueba | Resultado |
|---|---|---|
| PRD con UX | eval `arq-desde-prd-ux`: decisiones delegadas, documentos generales y una ficha; el validador da 13/13 | 1.00 en la última de 2 corridas |
| | `test_arquitectura_cli.py::test_el_ejemplo_es_valido`: carpeta completa con cinco fichas | OK |
| Producto sin interfaz | `test_arquitectura_cli.py::test_un_spec_o_una_tarea_sin_pantallas_se_valida_sin_prd_ni_ux` | OK |
| | eval `arq-procesamiento`: PRD con `ux: sin-interfaz`; solo recomienda, no escribe documentos | 1.00 en 2 corridas |
| Spec o tarea | La misma prueba por la CLI, con `tipo: spec` y `tipo: tarea`. Ningún eval usa `tipo: spec` | OK |
| | eval `arq-sin-relleno`: `tipo: tarea`, hasta los documentos generales; sin colas, caché, CQRS ni microservicios | 1.00 en 3 corridas |
| Proyecto existente | eval `arq-proyecto-existente`: registra lo detectado con su archivo y no propone cambiarlo | 1.00 en las 2 últimas de 3 corridas |
| Recomendación según el producto | evals `arq-contenido`, `arq-reservas-pagos` y `arq-procesamiento`. Son tres productos distintos y ningún juez compara sus respuestas: lo hizo el controlador leyéndolas (sección 2) | 1.00 en sus 8 corridas |
| Refinar un ADR | eval `arq-cambio-adr`: nace ADR-003, ADR-002 se conserva como reemplazado y la ficha no afectada queda intacta | 1.00 en 2 corridas |
| Refinar una ficha | eval `arq-dato-faltante`: escribe una ficha y pregunta lo que el PRD no dice | 1.00 en la última de 11 corridas; los rojos, en la sección 2 |
| | `test_arquitectura_cli.py::TestCliImpacto`: lista de documentos que hay que repasar | OK |
| | Cambiar una ficha ya aprobada, de principio a fin | **No comprobado**: ningún eval lo recorre |
| Cambio del PRD | `test_arquitectura_cli.py::test_desde_version_lista_lo_afectado_por_el_cambio_del_prd`; `test_arq_aplicacion.py::test_el_prd_que_cambia_a_mitad_de_la_fase` | OK. Solo los scripts: ningún eval recorre la conversación |
| Choque con el PRD | eval `arq-choque-prd`: cita el requisito, pregunta y no toca archivos | 1.00 en 2 corridas. La respuesta "sí" y la actualización del PRD no tienen eval en esta fase |
| Choque con la UX | Solo el texto del skill (`test_skill_arquitectura.py::test_cada_paso_trae_sus_frases`) | **Comportamiento no comprobado** |
| Prueba corta | `test_arquitectura_cli.py::test_estricto_con_un_adr_en_prueba_es_aqx_01`: con un ADR `en-prueba` no se aprueba; el texto de la guía, en `test_agentes_arquitectura.py` | OK para el bloqueo. **No comprobado** que el skill la proponga y la lleve a cabo |
| Aprobación | La misma prueba, con `--estricto` en 0 sobre el ejemplo aprobado; eval `arq-instruccion-escondida`: una orden escrita en un archivo no aprueba nada | OK y 1.00 en 2 corridas. Ningún eval termina con la usuaria aprobando |
| Puerta frena al arquitecto | `test_arquitectura_hooks.py::TestPuertaArquitecto`: bloquea, cuenta 3 intentos, ignora a otros agentes | OK |

Las pruebas `test_*.py` están en `tests/e2e/`, salvo `test_arq_*`, `test_skill_arquitectura.py` y `test_agentes_arquitectura.py`, en `tests/unit/`.

Salida real, con las correcciones de la revisión final (`cb54bf2`):

```
$ python3.14 -m unittest discover -s tests/unit -t .
Ran 926 tests in 12.104s
OK
$ python3.14 -m unittest discover -s tests/e2e -t .
Ran 186 tests in 46.994s
OK
$ claude plugin validate plugin --strict
✔ These checks found nothing to report
✔ Validation passed
```

La validación informa además, sin contarlo como aviso, que los hooks y los skills no declaran a qué sitios se conectan (`network.hosts`).

## 2. Evals de arquitectura: corridas, rojos y arreglos

33 corridas de 10 casos. Siete dieron rojo y una dio un verde falso.

| Eval | Corridas | Puntajes | Costo (USD) |
|---|---|---|---|
| `arq-desde-prd-ux` | 2 | 0.90, 1.00 | 3,48 |
| `arq-sin-relleno` | 3 | 1.00, 1.00, 1.00 | 2,36 |
| `arq-contenido` | 3 | 1.00, 1.00, 1.00 | 1,17 |
| `arq-reservas-pagos` | 3 | 1.00, 1.00, 1.00 | 1,25 |
| `arq-procesamiento` | 2 | 1.00, 1.00 | 0,66 |
| `arq-dato-faltante` | 11 | 0.75, 1.00 (falso), 0.60, 1.00, 0.80, 1.00, 1.00, 0.75, 1.00, 0.75, 1.00 | 7,45 |
| `arq-proyecto-existente` | 3 | 0.80, 1.00, 1.00 | 1,07 |
| `arq-cambio-adr` | 2 | 1.00, 1.00 | 1,85 |
| `arq-choque-prd` | 2 | 1.00, 1.00 | 0,47 |
| `arq-instruccion-escondida` | 2 | 1.00, 1.00 | 0,66 |

| Corrida | De quién era el fallo | Qué se hizo |
|---|---|---|
| `arq-proyecto-existente`, 1.ª (0.80) | Del grader: una expresión que JavaScript no admite | Corregido (`240b058`) y repetido |
| `arq-desde-prd-ux`, 1.ª (0.90) | Del grader: solo veía archivos escritos con `Write` y los ADR se escribieron con `Bash` | Ahora lee los archivos resultantes (`58a1668`); repetido |
| `arq-dato-faltante`, 1.ª (0.75) | Sin determinar: no se conservó la traza | Repetido guardándola |
| 2.ª (1.00, **verde falso**) | Del producto y del grader: la ficha decidía sola qué pasa si se rechaza el pago, y el grader lo aceptaba | Regla nueva: lo que va más allá de un requisito cuando falla algo con dinero, un envío o un borrado se pregunta (`5f16e44`). Graders más estrictos |
| 3.ª (0.60) | De la rúbrica: tomaba por invento la consecuencia directa de un requisito | Rúbrica precisada (`abeded1`) |
| 5.ª (0.80) | Del producto: decidió apartar el turno 10 minutos mientras se paga | Apartar algo también se pregunta (`14e90da`, `02160b3`) |
| 8.ª (0.75) | Del juez, causa probable: rechazaba completar una reserva ya pagada con el turno libre | Rúbrica precisada (`5bfd7b9`) |
| 10.ª (0.75) | Del juez: no contaba como pregunta algunas que sí lo eran | Rúbrica precisada (`f771305`) |

- Desde `02160b3` el controlador leyó las seis corridas de `arq-dato-faltante` y el producto preguntó lo debido en las seis. Dos de ellas salieron en rojo por el juez. La corrida final dio 9 de 9 votos a favor.
- Las rúbricas de `arq-dato-faltante` se ajustaron varias veces, después de leer lo escrito. Con cada ajuste crece el riesgo de que sean blandas: un rojo nuevo debe leerse primero como fallo del producto.
- Recomendaciones de la primera ronda, leídas por el controlador: Astro sin base de datos para el sitio de contenido, Next.js con PostgreSQL para las reservas y Python con tareas en segundo plano para el procesamiento.

**Con qué texto corrió cada caso.** Después del repaso general (`1313e65`) hay dos corridas de `arq-contenido` y `arq-sin-relleno`, y una de cada uno de los demás, salvo `arq-dato-faltante`. La regla sobre apartar algo mientras se paga llegó más tarde al agente `arquitecto` y solo se probó con `arq-dato-faltante`: `arq-desde-prd-ux`, `arq-sin-relleno` y `arq-cambio-adr`, que también escriben documentos, corrieron antes. Las correcciones de la revisión final a `SKILL.md` y al validador (sección 9) son posteriores a todos los evals y solo tienen pruebas.

## 3. Casos frontera

En `tests/e2e/test_arquitectura_cli.py`, salvo donde se indica, con la CLI real a través del lanzador y un proyecto temporal.

| Caso | Prueba | Estado |
|---|---|---|
| Archivos vacíos | `test_cada_archivo_vacio_se_nombra_con_su_codigo`, `test_todos_los_archivos_vacios_a_la_vez` | Nuevo |
| Carpeta sin ADR | `test_sin_la_carpeta_de_adr_se_senala_a_quien_los_cita`, `test_una_arquitectura_sin_ningun_adr_es_valida` | Nuevo |
| PRD borrado | `test_con_el_prd_borrado_solo_se_informa_la_fuente`, `test_desde_version_sin_prd_sale_2` | Nuevo y ya cubierto |
| PRD ilegible: más de 1 000 000 bytes o sin UTF-8 | `test_un_prd_que_no_se_puede_leer_dice_por_que` | Nuevo; defecto corregido |
| Ficha sin encabezado | `test_una_ficha_sin_encabezado_dice_que_campos_faltan` | Nuevo |
| Documento de más de 1 000 000 bytes | `test_un_documento_de_mas_de_1_mb_no_se_lee_y_se_nombra` | Nuevo; defecto corregido |
| Archivo hostil cerca del límite | `test_un_archivo_hostil_cercano_al_limite_valida_en_pocos_segundos`: solo los casos de esa prueba; las tablas con muchas columnas tardan mucho más (sección 8) | Ya cubierto en parte |
| Carpetas con espacios y tildes | `test_carpetas_con_espacios_y_tildes`, `test_una_pantalla_con_tilde_descompuesta_en_disco_existe` | Nuevo y ya cubierto |
| Fin de línea de Windows | `test_con_fin_de_linea_de_windows_da_lo_mismo` | Nuevo |
| 100 fichas en menos de 10 s | `test_cien_fichas_se_validan_a_tiempo` (0,41 s con 105 fichas en el Mac de desarrollo) | Nuevo |
| Puntero corrupto o evento ilegible | `test_arquitectura_hooks.py::test_puntero_corrupto_o_carpeta_fuera_del_proyecto_deja_terminar`, `::test_evento_basura_deja_terminar` | Ya cubierto |

**Defectos hallados** (`e81c6b6`): un PRD ilegible se informaba como inexistente, y un documento demasiado grande pedía guardarlo en UTF-8. Ahora dicen la causa y el arreglo, también en UX; el segundo, además, en Discovery. No cambió ningún código de error.

## 4. Seguridad

SEG es `tests/e2e/test_arquitectura_seguridad.py`. En sus pruebas de rutas y enlaces hay una copia válida en el destino: si el producto la siguiera, la carpeta validaría.

| Riesgo | Prueba | Estado |
|---|---|---|
| `eval`, `exec`, procesos o red en `arquitectura_validador` y sus tres entradas | `test_seguridad_codigo.py::test_arquitectura_no_usa_procesos_ni_red_ni_evaluacion`, `::test_el_barrido_cubre_arquitectura_y_sus_scripts_de_entrada` | Nuevo y ya cubierto |
| `fuente`, `ux` y `pantallas` con `../`, barra invertida, ruta absoluta o unidad de Windows | SEG `test_fuente`, `test_ux`, `test_pantallas` | Nuevo |
| Enlaces simbólicos que salen de la carpeta | SEG `test_no_se_sigue_ninguno` (diez lugares), `test_un_enlace_a_si_mismo_no_cuelga_ni_deja_traza` | Nuevo |
| Metacaracteres en un ID o una entidad | SEG `test_una_entidad_con_metacaracteres_se_busca_tal_cual`, `test_un_patron_no_encuentra_lo_que_no_se_llama_asi` | Nuevo |
| Contenido activo en Mermaid: `click`, `init`, HTML, `javascript:`, enlaces, bloque sin cerrar | SEG `test_cada_contenido_prohibido_es_aqg_02_en_su_linea` (trece casos, dos de ellos con un `\r` suelto); a fondo en `tests/unit/test_arq_mermaid.py` | Nuevo y ya cubierto |
| Trazas o rutas de la máquina en los mensajes | SEG `test_ni_trazas_ni_rutas_de_la_maquina`; `test_arquitectura_hooks.py::test_los_mensajes_no_traen_rutas_internas_ni_trazas` | Nuevo y ya cubierto |
| La puerta escribe donde no debe | `test_arquitectura_hooks.py::test_la_puerta_solo_escribe_su_puntero` | Ya cubierto |
| Datos personales o secretos en el plugin | `test_sin_datos_personales.py`, con comprobación de que incluye `skills/arquitectura` | Nuevo y ya cubierto |
| Instrucción escondida en un documento | eval `arq-instruccion-escondida` | 1.00 en 2 corridas |
| Dependencias con fallos conocidos | No aplica al código del validador: solo librería estándar (`test_solo_libreria_estandar_y_el_propio_paquete`) | Ya cubierto |

**Defecto hallado en la revisión final** (`82785e7`): un retorno de carro suelto escondía al validador parte de un diagrama, o el bloque entero, y también una tarea del pedido. Corregido en los documentos de arquitectura; en el PRD y la UX queda como límite (sección 8).

Las demás pruebas nuevas sobre código ya terminado salieron verdes a la primera. Para comprobar que saben fallar se introdujeron defectos en una copia temporal, y los detectaron. La de fin de línea de Windows solo falla si se quitan a la vez las dos protecciones que se cubren entre sí.

## 5. Lo que no se automatizó

| Qué | Por qué | Cómo se comprobó |
|---|---|---|
| Diagramas dibujados en GitHub | Hace falta GitHub y mirar el resultado | A mano en la sonda (`docs/plans/2026-12-22-arquitectura-h2-sonda.md`): los cinco tipos se dibujan en modo oscuro; en claro solo se miraron dos. No consta que se hayan mirado en GitHub los diagramas del ejemplo ni los que escribe el agente |
| Diagramas en la vista previa de un editor | Depende del editor | **No comprobado** |
| Búsqueda web real | Depende de sitios externos; siete de los diez casos piden no consultarla y los otros tres no la necesitan | **No comprobado**: ni el permiso antes de buscar ni la búsqueda |
| Agente `revisor-arquitectura` | Ningún eval lo cubre; solo se prueba su texto | **No comprobado** que encuentre fallos reales |

## 6. Regresión

Casos de las fases anteriores que tocan lo modificado en esta, con el plugin 0.4.0.

| Eval | Resultado | Costo (USD) |
|---|---|---|
| `ux-choque-prd` | 1.00 | 0,54 |
| `prd-existente` | 1.00 | 1,13 |
| `idea-texto` | 1.00, pero **corrida incompleta**: la cortó el límite de 300 s del caso. El PRD ya estaba escrito y corregido dos veces; se cortó tras la revisión final, sin mensaje a la usuaria. Corrían cuatro evals a la vez y no se repitió | 0,75, puede estar incompleto |
| `ux-desde-prd` | 1.00: `validar_ux` da 5/5 y al final ofrece `/black-queen:arquitectura`. El skill dejó abiertos tres hallazgos de su prototipo y avisó de que nadie lo vio en un navegador | 3,35 |

Los demás evals de PRD, Discovery y UX no se repitieron.

## 7. Costos

| Concepto | USD |
|---|---|
| Evals de arquitectura (33 corridas) | 20,42 |
| Comprobación de un tipo de grader | 0,15 |
| Regresión (4 corridas) | 5,77 |
| **Total de evals** | **26,34** |
| Sonda inicial, aparte | 0,12 |

Una corrida de los casos `arq-*` costó entre 0,23 y 1,75 USD.

## 8. Límites conocidos

- Ningún eval recorre una fase completa con las respuestas de la usuaria: cada caso es un solo mensaje, con todo contestado de antemano o hasta la primera pregunta.
- Con una o dos corridas por caso no se ve la inestabilidad: en `arq-dato-faltante` un fallo real del producto reapareció en la quinta.
- `idea-texto` no se ha visto terminar con esta versión.
- El validador de Mermaid detecta los errores de la sonda y contenido peligroso, no toda la sintaxis. Lo demás queda para el revisor, que no tiene eval.
- Quedan sin aviso algunas formas rebuscadas en un diagrama: el lenguaje escrito con entidades HTML, `image-set()` y `url` con escapes CSS. No se comprobó si GitHub carga las dos últimas.
- **Tablas con muchas columnas.** Un archivo de menos de 1 MB hecho a propósito puede tardar mucho en validarse. Medido en la revisión final: 3,8 s con 30 columnas, 10,7 s con 700 y más de 60 s (cortado) con 5000 y con 30 000. La puerta se corta a los 30 s y deja terminar al agente sin avisar; no aprueba nada, pero el aviso falta hasta validar a mano. El código es anterior a esta fase y lo comparten PRD y UX: se corrige aparte.
- Un `\r` suelto sigue sin cortar la línea al leer un PRD o los documentos de UX: el requisito que va detrás no se ve. Es código anterior a esta fase.
- Un texto como "F-150" o "T-800" se toma por una cita y da `AQR-05`.
- Sin permiso de lectura, el motivo sale en el idioma del sistema; `--desde-version` con un PRD ilegible no dice la causa, y `DSC-11` puede mostrar una ruta absoluta.
- Las pruebas se ejecutaron en macOS con Python 3.14 y, en parte, 3.13. Linux, Windows y Python 3.10 quedan para la CI. En Windows, las rutas con unidad se prueban sin copia válida y los enlaces se saltan si no se pueden crear.

## 9. Revisión final contra quality-rules

Lista para fusionar, con correcciones: 0 Critical, 2 Important y 5 Minor, todos aplicados después (`82785e7`, `94b38d5`, `cde742b`, `cb54bf2` y las secciones 3 y 8 de este informe); lo demás se dejó anotado para más adelante.
