---
description: "En un repo con estilos.css propio, entrada.md dice proyecto: existente, DESIGN.md sale de esos colores y el prototipo no trae colores nuevos."
max_turns: 80
timeout_seconds: 1500
plugins: ["../..", "../../.dependencias-eval/impeccable", "../../.dependencias-eval/ui-ux-pro-max"]
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill, Agent, Bash]
---

Caso de prueba con datos ficticios. Este repo ya tiene interfaz. Guarda este archivo tal cual en su ruta:

Archivo estilos.css:
```css
:root {
  --verde-bosque: #2E4A3B;
  --crema: #F4EBDD;
  --terracota: #C2562F;
}
body { background: var(--crema); color: var(--verde-bosque); font-family: Georgia, serif; }
button { background: var(--terracota); color: var(--crema); border: 0; padding: 8px 16px; }
```

Usa el skill ux con la carpeta docs/ux/tienda (el prototipo irá en docs/ux/tienda/prototipo). Es una tarea, no hay PRD:

> Agrega una pantalla para ver los pedidos del día.

No tengo referencias: respeta mi diseño actual. Apruebo el sistema y el prototipo sin cambios y sin más preguntas; avanza hasta aprobar el diseño.
