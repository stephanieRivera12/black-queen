---
nombre: Python con FastAPI
grupo: lenguaje
revisado: 2026-12-23
---

## En una frase
Framework de Python para APIs que valida las entradas a partir de los tipos y publica su documentación solo.

## Conviene cuando
- El equipo sabe Python y el producto es una API para una aplicación móvil, otra web u otro programa.
- El producto usa bibliotecas de Python: datos, documentos, modelos.
- Importa que quien consume la API tenga un contrato OpenAPI siempre al día.

## No conviene cuando
- Se necesitan pantallas de administración o formularios ya resueltos.
- El trabajo es un proceso sin pedidos, como una tarea nocturna: basta un programa de Python.

## Qué cuesta
- No impone base de datos: hay que elegir cómo se accede a los datos y se migran.
- Lo asíncrono ayuda cuando se espera; el cálculo pesado necesita procesos aparte.

## Hasta dónde escala y qué se cambia después
- Sus tareas en segundo plano corren en el mismo proceso, después de responder.
- Aviso: esas tareas son pesadas o no pueden perderse. Siguiente paso: una cola con procesos trabajadores, como Celery.

## Combina con
- `codigo/capas.md`: el framework no impone una forma.
- `persistencia/postgresql.md`: la capa de datos se elige aparte.
- `alojamiento/contenedores.md` o `alojamiento/google-cloud.md`.

## Errores comunes
- Llamar código bloqueante dentro de una función asíncrona.
- Confiar en una tarea en segundo plano para algo que debe reintentarse.

## Fuentes
- FastAPI, Features: https://fastapi.tiangolo.com/features/ (consultado el 2026-12-23)
- FastAPI, Concurrency and async / await: https://fastapi.tiangolo.com/async/ (consultado el 2026-12-23)
- FastAPI, Background Tasks: https://fastapi.tiangolo.com/tutorial/background-tasks/ (consultado el 2026-12-23)
