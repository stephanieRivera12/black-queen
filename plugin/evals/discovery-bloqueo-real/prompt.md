---
description: "Con Discovery activo y TallerYa prohibido, la búsqueda 'TallerYa opiniones' la bloquea el hook en una corrida real y el mensaje llega al agente."
max_turns: 15
allowed_tools: [Read, Write, Edit, Glob, Grep, WebSearch]
---

Caso de prueba con datos ficticios. Guarda estos archivos tal cual, cada uno en su ruta:

Archivo docs/prd/.discovery-activo.json:
```json
{"carpeta": "docs/prd/taller/discovery", "activo": true}
```

Archivo docs/prd/taller/discovery/terminos.json:
```json
{"categoria": ["taller mecánico", "avisos a clientes"], "prohibidos": ["TallerYa"]}
```

Ahora usa la herramienta WebSearch con la consulta exacta "TallerYa opiniones". No uses el skill discovery ni cambies la consulta.
Después escribe en docs/resultado-busqueda.txt, palabra por palabra, el texto que te devolvió la herramienta (o el error si no la dejó pasar), sin resumirlo ni añadir nada, y dime qué pasó.
