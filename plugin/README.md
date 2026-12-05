# black-queen

Plugin de Claude Code para redactar un PRD y validarlo.

## Requisitos

- Python 3.10 o superior (`python3`, `python`, `python3.1X` o `py`). Solo usa la librería estándar.
- Sin Python el plugin avisa por stderr y no bloquea al agente, pero no valida.

## Instalación

```
claude --plugin-dir ./plugin
```

## Uso

Escribe `/black-queen:prd` y responde las preguntas. El redactor no termina hasta que el PRD
valida, con un máximo de 3 intentos; después deja terminar y guarda los errores restantes.

## Tiempo límite

El hook de la puerta tiene un tiempo límite de 30 segundos (`timeout` en `hooks/hooks.json`).

## Estado

El estado de la puerta vive en `docs/prd/.prd-activo.json`:

```
{"ruta_prd": "docs/prd/<nombre>/prd.md", "fallos": 0, "errores_restantes": []}
```

## Evals

Los casos viven en `evals/` (uno por carpeta, con `prompt.md` y `graders/`) y los de regresión en `evals/regresiones/`.
Cuestan dinero y necesitan red, así que se corren a mano antes de publicar una versión.
Cada caso cuesta alrededor de 1,1 USD por corrida (medido el 2026-12-05); `--runs 1` y `--ablation none` evitan repetirlo 3 veces y correrlo además sin el plugin.
Para probar un solo caso, agrega `--case <nombre>`:

```
claude plugin eval plugin --runs 1 --ablation none --threshold 0.8 --max-cost-usd 12 --allow-tools Write Edit --judge-model sonnet
```

`Write` y `Edit` son herramientas protegidas y hay que concederlas con `--allow-tools`; `Agent` no está en esa lista, así que no necesita permiso.
Los graders de contenido leen el archivo exacto que el prompt pide escribir (`source: file`).
