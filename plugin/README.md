# black-queen

Plugin de Claude Code para redactar un PRD y validarlo.

## Requisitos

- Python 3.9 o superior (`python3`, `python` o `py`). Solo usa la librería estándar.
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
