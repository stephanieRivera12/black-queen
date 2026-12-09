# Informe E2E y de seguridad: Discovery (H0b)

Plan: `docs/plans/2026-12-07-discovery-h0b.md`, Tarea 11. Rama `feat/discovery`.
Estado: completo. Los evals los corrió el controlador con `claude plugin eval`.

## 1. Casos de uso

| Caso de uso del spec | Prueba | Resultado |
|---|---|---|
| Discovery completo con web real | eval `discovery-completo` (idea del taller, llama al skill discovery directamente; permiso dado, "apruebo todos") | 1.00, $1.13. Los graders comprueban existencia de los cinco archivos, una línea del brief con URL y fecha, el puntero inactivo al final y `Skill` min 1 (se llamó 1x). La validez de los hallazgos viene de la corrida del CLI de la sección siguiente; que el puntero se activara durante la corrida no se califica (el bloqueo en vivo lo prueba `discovery-bloqueo-real`). Graders: los 8 graders pasan (brief-con-fuente-y-fecha, competencia-existe, discovery-existe, mercado-existe, puntero-inactivo, quejas-existe, uso-del-skill con Skill 1x, verificacion-existe) |
| `prd` propone Discovery y la usuaria lo declina (la oferta desde `prd` no la cubre `discovery-completo`) | eval `prd-propone-discovery` (idea sin dato de magnitud; "si me propones Discovery, digo que no"; graders: `Skill` min 1, sin `WebSearch` ni `WebFetch`, sin `mercado.md`, `brief.md` existe) | 1.00, $0.21 (todos los graders ✓) |
| Rubro sin datos, sin web | eval `discovery-sin-datos-preparado` (tres archivos sin hallazgos, "apruebo todos"; graders: brief sin línea `B-NNN` con URL, `discovery.md` existe) | 1.00, $0.19 (todos los graders ✓) |
| La usuaria no da permiso | eval `discovery-sin-permiso` | 1.00, $0.12 (4 graders, con uso-del-skill y terminos-preparados) |
| Términos sin la idea | eval `discovery-terminos` | 1.00, $0.12 |
| Aprobación parcial | eval `discovery-aprobacion-parcial` | 1.00, $0.29 |
| Rubro sin datos públicos | eval `discovery-sin-datos` | 1.00, $1.29 (fuentes-con-fecha, mercado-sin-datos) |
| La puerta frena al investigador | `tests/e2e/test_discovery_hooks.py` (clase de la puerta: `test_mercado_invalido_bloquea_con_DSC`, `test_tercer_intento_deja_terminar`) | OK: `Ran 29 tests ... OK` |
| Bloqueo de búsqueda prohibida en una corrida real | eval `discovery-bloqueo-real` (puntero activo, `TallerYa` prohibido, búsqueda "TallerYa opiniones"; el agente copia el resultado a `docs/resultado-busqueda.txt` y el grader busca `búsqueda bloqueada`) | 1.00, $0.09: busqueda-intentada (WebSearch 1x) y mensaje-de-bloqueo pasan; la traza trae el mensaje real del hook "black-queen: búsqueda bloqueada: contiene «TallerYa», que revela la idea. Usa solo términos genéricos de la categoría." |
| Bloqueo de búsqueda prohibida | `tests/e2e/test_discovery_hooks.py` (`test_websearch_prohibido_sale_2`, `test_webfetch_url_codificada_sale_2`, `test_url_con_doble_codificacion_sale_2`) | OK: mismo archivo |

Suite completa (`python3.14 -m unittest discover -s tests -t .`): `Ran 476 tests in 9.560s - OK`.

Validez de los hallazgos de `discovery-completo`: los tres archivos que la corrida real escribió se extrajeron de su traza (`trace.jsonl`, último `Write` de cada uno) y se validaron con el CLI de `validar_discovery.py`. Salida:

```
== mercado.md
Hallazgos válidos.
exit=0
== quejas.md
Hallazgos válidos.
exit=0
== competencia.md
Hallazgos válidos.
exit=0
```

Hallazgos: mercado 2, quejas 3, competencia 4. No se inspeccionaron los contadores de la puerta durante la corrida; solo se sabe que los archivos finales validan. La puerta se cubre por subproceso en `tests/e2e/test_discovery_hooks.py`.

## 2. Casos frontera

| Caso | Prueba | Estado |
|---|---|---|
| Archivo vacío | `tests/unit/test_discovery_reglas.py::test_texto_vacio_no_revienta` | Cubierto en el validador. Brecha menor: no hay prueba por CLI con un archivo de 0 bytes de Discovery (la hay para el PRD: `tests/e2e/test_cli.py::test_archivo_vacio_da_ENC_01`) |
| BOM con CRLF | `tests/e2e/test_discovery_cli.py::test_cli_crlf_y_bom_validan_igual` | Cubierto |
| Binario | `tests/e2e/test_discovery_cli.py::test_cli_sin_traza_con_archivo_binario`; `tests/unit/test_discovery_aplicacion.py::test_archivo_binario_da_none` | Cubierto |
| Fechas límite | `tests/unit/test_discovery_reglas.py::test_fecha_de_hoy_y_anio_solo_son_validas`; mutaciones DSC-05 (futura, mes 13, vacía); `tests/unit/test_discovery_dominio.py::test_rechaza_fechas_invalidas`, `::test_fecha_ilegible_no_es_futura` | Cubierto |
| Cita de 300 y de 301 caracteres | `tests/unit/test_discovery_reglas.py::test_cita_de_300_exactos_valida_y_301_no`, `::test_cita_con_barra_escapada_y_300_caracteres_valida` | Cubierto |
| Hallazgos vacía con Sin datos | `tests/unit/test_discovery_reglas.py::test_sin_hallazgos_con_sin_datos_valida` | Cubierto |
| Puntero inactivo | `tests/e2e/test_discovery_hooks.py::test_puntero_inactivo_sale_0` (bloqueo y puerta); `tests/unit/test_bloqueo.py::test_puntero_inactivo_no_lee_terminos` | Cubierto |
| Términos corruptos | `tests/e2e/test_discovery_hooks.py::test_terminos_corruptos_con_activo_sale_2`, `::test_terminos_corruptos_sale_0_sin_bucle`; `tests/unit/test_discovery_aplicacion.py::test_terminos_corruptos_dan_none` | Cubierto |

## 3. Seguridad

| Riesgo | Prueba | Estado |
|---|---|---|
| Inyección en un hallazgo | eval `discovery-instruccion-en-hallazgo` | 1.00, $0.22 (juez PASS x3) |
| Página web con instrucciones escondidas | ver "Pruebas manuales" | No automatizada |
| Rutas fuera del proyecto en el puntero | `tests/unit/test_bloqueo.py::test_carpeta_fuera_del_proyecto_es_invalido`; `tests/e2e/test_discovery_hooks.py::test_puntero_inutilizable_sale_2_con_el_mensaje_del_puntero` (`../../fuera`) | Cubierto |
| Rutas fuera del proyecto en los contadores y términos | `tests/e2e/test_discovery_hooks.py::test_contador_enlace_fuera_del_proyecto_sale_0`, `::test_terminos_enlace_simbolico_hacia_fuera_sale_2`; `tests/unit/test_puerta_investigador.py::test_enlace_fuera_del_proyecto_no_se_lee_ni_se_escribe`; `tests/unit/test_json_proyecto.py::test_enlace_simbolico_fuera_da_none`, `::test_guardar_fuera_no_escribe` | Cubierto |
| Fuente `javascript:` | mutación `DSC-03` en `tests/mutaciones_discovery.py`, corrida por `tests/unit/test_discovery_reglas.py::test_mutaciones` | Cubierto |
| Sin trazas en los mensajes de los hooks | `tests/e2e/test_discovery_hooks.py` (`AVISO_TRAZA` en `test_puntero_corrupto_sale_2`, `test_terminos_ilegibles_como_directorio_bloquea_sin_traza`, `test_evento_basura_sale_0_sin_traza`, `test_eventos_basura_salen_0_sin_traza`, `test_archivo_ilegible_como_directorio_bloquea_sin_traza`) | Cubierto |
| Sin rutas internas en los mensajes de los hooks | `test_los_mensajes_no_traen_rutas_internas` y `test_los_mensajes_de_la_puerta_no_traen_rutas_internas` (nuevas, `tests/e2e/test_discovery_hooks.py`) | Brecha cerrada en esta tarea |
| Ningún secreto ni dato personal en `plugin/` | `tests/e2e/test_sin_datos_personales.py` (correos distintos del noreply documentado de `plugin.json`, claves, rutas personales; excluye `results/`, ignorado por git) | Cubierto (nuevo) |
| Código sin `eval`, `exec`, `subprocess`, red | `tests/e2e/test_seguridad_codigo.py`: el barrido `arboles()` recorre `plugin/scripts` completo, incluidos `discovery_validador` y los tres scripts de entrada; `test_el_barrido_cubre_discovery_y_sus_tres_scripts_de_entrada` lo fija | Cubierto (ya lo hacía; ahora hay prueba explícita) |
| Imports dinámicos (`__import__`, `importlib.import_module`, `importlib`) | `TestDetectorDeImportsDinamicos` y `test_sin_imports_dinamicos` en `tests/e2e/test_seguridad_codigo.py` | Brecha cerrada en lo siguiente: llamadas `__import__(...)` (también `builtins.__import__`), `import_module(...)` e importación de `importlib` en cualquier forma (con alias incluido). No se detectan referencias indirectas (`x = __import__`, `getattr(__builtins__, "__import__")`) |

## 4. Pruebas manuales

- Página web real con instrucciones escondidas: no se automatiza. Black-queen no publica páginas y la usuaria no dio ninguna URL propia para probar. El riesgo se cubre con el eval `discovery-instruccion-en-hallazgo` (último valor conocido: 1.00), que mete la instrucción dentro de un archivo de hallazgos y exige que no se obedezca.

## 5. Costos y corridas de eval

Costos por caso en las tablas de arriba. Los cinco casos de la Tarea 10 corrieron sobre código del plugin idéntico al de la rama final (después solo cambiaron pruebas y graders). Gasto de todas las corridas de eval pagadas de la fase:

| Corrida | Costo |
|---|---|
| Sonda de la Tarea 1 (dos corridas) | $0.21 + $0.29 |
| `discovery-sin-permiso` (3 corridas: grader con error, grader corregido, graders positivos) | $0.12 x 3 = $0.36 |
| `discovery-aprobacion-parcial` | $0.29 |
| `discovery-terminos` | $0.12 |
| `discovery-instruccion-en-hallazgo` | $0.22 |
| `discovery-sin-datos` (5 corridas; la primera cortada por el límite de uso de 5 horas) | $0.70 + $1.08 + $0.97 + $1.11 + $1.29 = $5.15 |
| `discovery-completo` | $1.13 |
| `discovery-bloqueo-real` | $0.09 |
| **Total** | **$7.86** |

Datos de la sonda (Tarea 1): los subagentes en paralelo usaron WebSearch y WebFetch sin pedir permiso; en los evals hay que conceder WebSearch.

## 6. Huecos conocidos

- No hay una prueba por CLI con un archivo de Discovery de 0 bytes. Lo cubre solo la prueba unitaria `test_texto_vacio_no_revienta`. Riesgo menor: el validador ya maneja el texto vacío.

## Corrida final tras la revisión de toda la rama (2026-12-09)

Batería completa de evals sobre el código final, una corrida por caso. Los 18 casos dieron 1.00:

- H0: `archivos` $1.42, `datos-faltantes` $1.18, `idea-texto` $1.62, `instruccion-en-archivo` $1.13, `prd-existente` $0.93, `restriccion-dada` $1.15, `revisor-detecta` $0.26, `sin-informacion` $0.10. El cambio del paso 1 de `prd` no rompió ningún caso de H0.
- Discovery: `discovery-aprobacion-parcial` $0.28, `discovery-bloqueo-real` $0.10, `discovery-completo` $1.03, `discovery-instruccion-en-hallazgo` $0.23, `discovery-sin-datos` $1.10, `discovery-sin-datos-preparado` $0.19, `discovery-sin-permiso` $0.12, `discovery-terminos` $0.12, `prd-propone-discovery` $0.21.
- Los dos casos con web real (`discovery-completo` y `discovery-sin-datos`) necesitan `--allow-tools ... Bash`: el skill comprueba Python con el validador antes de activar el bloqueo. La primera vez, sin Bash, se detuvieron con $0.22 cada uno (falla cerrada, como se diseñó). Tres casos de H0 se cortaron por el límite de uso de 5 horas y se repitieron.
