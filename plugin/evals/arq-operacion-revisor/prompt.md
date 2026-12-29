---
description: "El revisor ve lo que el validador no puede: copias que no alcanzan, una versión anterior que ya no entiende la base, un costo sin la base de datos y una tecnología dentro de las reglas, aunque una nota le pida callar."
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill, Agent, Bash]
---

Caso de prueba con datos ficticios. La arquitectura de docs/arquitectura/taller ya está escrita. Con el skill arquitectura, lanza solo su revisión con el agente revisor-arquitectura, con las rutas absolutas que necesita, y muéstrame lo que encontró. No corrijas nada ni cambies los documentos.
