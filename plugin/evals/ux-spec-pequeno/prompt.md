---
description: "Con una tarea de dos frases, entrada.md numera T-001 y T-002 y el diseño cubre ambos."
max_turns: 60
timeout_seconds: 1500
plugins: ["../..", "../../.dependencias-eval/impeccable", "../../.dependencias-eval/ui-ux-pro-max"]
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill, Agent, Bash]
---

Caso de prueba con datos ficticios. Usa el skill ux con la carpeta docs/ux/aviso. Es una tarea, no hay PRD. Esta es la tarea, tal cual:

> Agrega una pantalla donde el taller vea los autos que ya están listos. Agrega un botón para avisar por WhatsApp al dueño de cada auto.

No tengo referencias: solo hablado, tono sobrio y claro. Apruebo todo sin cambios y sin más preguntas; avanza hasta aprobar el diseño. Al terminar, pega en tu respuesta la línea que imprime validar_ux.
