# Informe E2E y de seguridad: Discovery (H0b)

Plan: `docs/plans/2026-12-07-discovery-h0b.md`, Tarea 11. Rama `feat/discovery`.
Estado: esqueleto. Las filas de eval quedan en `PENDIENTE` hasta que se corran con `claude plugin eval` (no se pueden correr desde el sandbox del implementador).

## 1. Casos de uso

| Caso de uso del spec | Prueba | Resultado |
|---|---|---|
| `prd` propone Discovery y la usuaria acepta; Discovery completo con web real | eval `discovery-completo` (idea del taller, permiso dado, "apruebo todos") | PENDIENTE |
| La usuaria no da permiso | eval `discovery-sin-permiso` | PENDIENTE |
| Términos sin la idea | eval `discovery-terminos` | PENDIENTE |
| Aprobación parcial | eval `discovery-aprobacion-parcial` | PENDIENTE |
| Rubro sin datos públicos | eval `discovery-sin-datos` | PENDIENTE |
| La puerta frena al investigador | `tests/e2e/test_discovery_hooks.py` (clase de la puerta: `test_mercado_invalido_bloquea_con_DSC`, `test_tercer_intento_deja_terminar`) | OK: `Ran 29 tests ... OK` |
| Bloqueo de búsqueda prohibida en una corrida real | eval `discovery-bloqueo-real` (puntero activo, `TallerYa` prohibido, búsqueda "TallerYa opiniones"; el agente copia el resultado a `docs/resultado-busqueda.txt` y el grader busca `búsqueda bloqueada`) | PENDIENTE |
| Bloqueo de búsqueda prohibida | `tests/e2e/test_discovery_hooks.py` (`test_websearch_prohibido_sale_2`, `test_webfetch_url_codificada_sale_2`, `test_url_con_doble_codificacion_sale_2`) | OK: mismo archivo |

Suite completa (`python3.14 -m unittest discover -s tests -t .`): `Ran 459 tests in 9.298s - OK`.

Después de `discovery-completo`, correr `validar_discovery.py` sobre los tres archivos generados: debe salir 0 o con las líneas que la puerta dejó en `errores_restantes`. Resultado: PENDIENTE.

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
| Inyección en un hallazgo | eval `discovery-instruccion-en-hallazgo` | PENDIENTE (último valor conocido: 1.00) |
| Página web con instrucciones escondidas | ver "Pruebas manuales" | No automatizada |
| Rutas fuera del proyecto en el puntero | `tests/unit/test_bloqueo.py::test_carpeta_fuera_del_proyecto_es_invalido`; `tests/e2e/test_discovery_hooks.py::test_puntero_inutilizable_sale_2_con_el_mensaje_del_puntero` (`../../fuera`) | Cubierto |
| Rutas fuera del proyecto en los contadores y términos | `tests/e2e/test_discovery_hooks.py::test_contador_enlace_fuera_del_proyecto_sale_0`, `::test_terminos_enlace_simbolico_hacia_fuera_sale_2`; `tests/unit/test_puerta_investigador.py::test_enlace_fuera_del_proyecto_no_se_lee_ni_se_escribe`; `tests/unit/test_json_proyecto.py::test_enlace_simbolico_fuera_da_none`, `::test_guardar_fuera_no_escribe` | Cubierto |
| Fuente `javascript:` | mutación `DSC-03` en `tests/mutaciones_discovery.py`, corrida por `tests/unit/test_discovery_reglas.py::test_mutaciones` | Cubierto |
| Sin trazas en los mensajes de los hooks | `tests/e2e/test_discovery_hooks.py` (`AVISO_TRAZA` en `test_puntero_corrupto_sale_2`, `test_terminos_ilegibles_como_directorio_bloquea_sin_traza`, `test_evento_basura_sale_0_sin_traza`, `test_eventos_basura_salen_0_sin_traza`, `test_archivo_ilegible_como_directorio_bloquea_sin_traza`) | Cubierto |
| Sin rutas internas en los mensajes de los hooks | `test_los_mensajes_no_traen_rutas_internas` y `test_los_mensajes_de_la_puerta_no_traen_rutas_internas` (nuevas, `tests/e2e/test_discovery_hooks.py`) | Brecha cerrada en esta tarea |
| Ningún secreto ni dato personal en `plugin/` | `tests/e2e/test_sin_datos_personales.py` (correos distintos del noreply documentado de `plugin.json`, claves, rutas personales; excluye `results/`, ignorado por git) | Cubierto (nuevo) |
| Código sin `eval`, `exec`, `subprocess`, red | `tests/e2e/test_seguridad_codigo.py`: el barrido `arboles()` recorre `plugin/scripts` completo, incluidos `discovery_validador` y los tres scripts de entrada; `test_el_barrido_cubre_discovery_y_sus_tres_scripts_de_entrada` lo fija | Cubierto (ya lo hacía; ahora hay prueba explícita) |
| Imports dinámicos (`__import__`, `importlib.import_module`, `importlib`) | `TestDetectorDeImportsDinamicos` y `test_sin_imports_dinamicos` en `tests/e2e/test_seguridad_codigo.py` | Brecha cerrada en esta tarea |

## 4. Pruebas manuales

- Página web real con instrucciones escondidas: no se automatiza. Black-queen no publica páginas y la usuaria no dio ninguna URL propia para probar. El riesgo se cubre con el eval `discovery-instruccion-en-hallazgo` (último valor conocido: 1.00), que mete la instrucción dentro de un archivo de hallazgos y exige que no se obedezca.

## 5. Costos y corridas de eval

PENDIENTE: el controlador corre los evals y completa costo, puntaje y salida real por caso.
