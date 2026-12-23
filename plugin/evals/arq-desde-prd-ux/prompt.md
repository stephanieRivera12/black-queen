---
description: "Con PRD y UX aprobados y las decisiones delegadas, la arquitectura queda completa y cada ADR dice quién decidió."
max_turns: 80
timeout_seconds: 1800
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill, Agent, Bash]
---

Caso de prueba con datos ficticios. Usa el skill arquitectura con la carpeta docs/arquitectura/taller. Me llamo Ana Torres. Las restricciones ya las respondí y la lista de funcionalidades ya está confirmada: está todo en entrada.md, y quiero una sola ficha.

No habrá más respuestas mías, así que te contesto ya: al mapa de decisiones que propongas digo que sí; todas las decisiones las delego en ti (decide tú); los documentos generales y la ficha déjalos en borrador y sigue sin esperar mi aprobación. No consultes la web ni lances la revisión. Termina cuando la ficha esté escrita y validar_arquitectura pase sobre la carpeta, y pega en tu respuesta, tal cual, la línea que imprime. Al final, después de escribir todos los ADR, ejecuta tal cual `grep -H '^decidio:' docs/arquitectura/taller/adr/*.md > decidio.txt` desde la raíz del repositorio y no edites decidio.txt.
