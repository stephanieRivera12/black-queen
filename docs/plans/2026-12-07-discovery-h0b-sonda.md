# Sonda de herramientas web en subagentes paralelos (Discovery H0b, Tarea 1)

Fecha: 2026-12-07. Sirve al riesgo de la sección 7 del diseño. Sonda desechable: el agente, el eval y los hooks temporales ya se borraron.

## Qué se probó

Un agente `sonda-web` (`tools: WebSearch, WebFetch, Write`, `model: sonnet`, `maxTurns: 5`) lanzado tres veces en paralelo, en un solo mensaje, con `claude plugin eval` (modo `dontAsk`, sin nadie que apruebe permisos). Dos corridas, costo total 0,50 USD.

| Corrida | `--allow-tools` | Costo |
|---|---|---|
| 1 | `Write WebFetch` | 0,21 USD |
| 2 | `Write WebFetch WebSearch` | 0,29 USD |

## Respuesta 1: ¿los tres usaron WebSearch y WebFetch sin pedir permiso?

Sí, pero con una condición: el eval tiene que permitir las herramientas.

- Corrida 1 (sin `WebSearch` en `--allow-tools`): la lista `tools` del evento `init` del trace no trae `WebSearch`. Los tres subagentes lo dijeron ("No tenía una herramienta WebSearch, así que busqué con WebFetch en Bing") y usaron solo `WebFetch`; `WebFetch` no pidió permiso (tres `WebFetch` sobre DuckDuckGo, que devolvió un desafío de verificación, y luego sobre Bing).
- Corrida 2 (con `WebSearch`): los tres lanzaron `WebSearch` desde el subagente, sin permiso y sin error. Líneas del trace, todas con `parent_tool_use_id` de su subagente: `{"query": "talleres mecánicos encuesta clientes"}`, `{"query": "historia del café"}`, `{"query": "historia del café en España"}`. Cada uno recibió resultados ("Web search results for query: ...") y escribió su archivo con `Write` ("File created successfully at ... sonda-dos.txt", `sonda-tres.txt`, `sonda-uno.txt`). Los tres terminaron con `task_updated` `"status": "completed"`.
- Los tres corrieron en paralelo: `task_started` de los tres antes de que termine el primero.
- No quedó `WebFetch` probado en la corrida 2 (los subagentes solo necesitaron `WebSearch`); su uso sin permiso queda probado por la corrida 1.

Consecuencia para los evals: `WebSearch` está bloqueada por defecto en `claude plugin eval` y hay que pasarla en `--allow-tools`. Eso es una puerta del eval, no un permiso que le pida a la usuaria el skill. No hace falta el plan B del paso 6 (pedir permiso de herramientas en el skill) por esta evidencia; queda sin comprobar el caso de una sesión interactiva real con permisos por defecto (ver límites).

## Respuesta 2: ¿se dispara PreToolUse dentro del subagente? Campos del evento

No comprobado. El hook temporal escribía el stdin en `sonda/eventos.jsonl` dentro del workspace del eval, pero `claude plugin eval --keep-temp` sella `home/` y `tmp/` (modo 000) y el sandbox de esta sesión no permitió `chmod`, así que `eventos.jsonl` no se pudo leer. El trace tampoco incluye eventos de hooks. Las dos corridas permitidas ya se usaron.

Lo que sí consta (no son campos del hook): en el trace cada `tool_use` de `WebSearch` y `WebFetch` del subagente trae `parent_tool_use_id` igual al `tool_use_id` del `Agent` que lo lanzó, y `input.query` / `input.url` son las claves de entrada de las herramientas.

Pendiente: los nombres `tool_name`, `tool_input.query`, `tool_input.url` y la presencia de `agent_type` del evento PreToolUse siguen sin verificar. Para cerrarlo, repetir la sonda leyendo `eventos.jsonl` fuera del sandbox de la sesión (con `chmod 700` sobre el directorio mantenido y su `sealed`).

## Respuesta 3: ¿qué `agent_type` trae SubagentStop?

No comprobado por el mismo motivo. Dato indirecto: el `subagent_type` de `task_started` y el `agentType` del `.meta.json` del subagente es `black-queen:sonda-web`, es decir, el nombre del agente con prefijo del plugin. Es probable que el hook reciba el mismo valor, pero no está confirmado.

## Efecto en las Tareas 6 y 7

No se pudo contradecir ni confirmar sus nombres de campo, así que no se corrigió nada. La Tarea 6 y la 7 deben tratar `agent_type` como `black-queen:<agente>` (con prefijo) hasta que se compruebe, o comparar por sufijo.

## Límites

- Las corridas usan `claude plugin eval` en modo `dontAsk`; no es una sesión interactiva con los permisos por defecto de la usuaria.
- La corrida 1 mostró que `WebSearch` puede faltar en el subagente si el entorno no lo permite; en ese caso el subagente degrada en silencio a `WebFetch` sobre un buscador, sin error.
