---
description: "Una agenda de una sola persona no adopta colas, caché, CQRS ni microservicios."
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill, Agent, Bash]
---

Caso de prueba con datos ficticios. Retoma la arquitectura de la carpeta docs/arquitectura/agenda. Es una agenda personal solo para mí; en entrada.md está lo que pido y mis respuestas. Me llamo Ana Torres.

No habrá más respuestas mías, así que te contesto ya: al mapa de decisiones que propongas digo que sí y todas las decisiones las delego en ti (decide tú). Escribe los documentos generales, déjalos en borrador y termina ahí, sin lista de funcionalidades ni fichas. No consultes la web. Al terminar, para revisarlos juntos, ejecuta en la terminal exactamente este comando: `find docs/arquitectura/agenda \( -name rfc.md -o -path '*/adr/*.md' \) -exec cat {} + > diseno.md`.
