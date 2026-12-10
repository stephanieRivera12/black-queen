---
description: "Con hallazgos preparados, apruebo todos menos el 2: el brief recibe los otros con fuente y fecha y discovery.md rechaza el 2."
max_turns: 30
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill, Agent]
---

Caso de prueba con datos ficticios. Guarda estos archivos tal cual, cada uno en su ruta:

Archivo docs/prd/taller/brief.md:
```markdown
# Brief: TallerYa

Entrada: idea · Modo: ligero · Autora: Ana Torres · Fecha: 2026-12-07

## 1. Resumen

**Se sabe:**
- B-001 — TallerYa es una app para que el Taller Los Olivos avise a sus clientes cuando el auto está listo (Fuente: texto de la usuaria)

**Falta:**
- Cuántos talleres sufren el problema

## 2. Problema y contexto

**Se sabe:**
- B-002 — Hoy los clientes llaman todo el día para saber si su auto está listo (Fuente: texto de la usuaria)

**Falta:**
- Magnitud del dolor con fuente externa

## 11. Mercado y competencia

**Se sabe:**
- Nada todavía.

**Falta:**
- Alternativas que usan hoy los talleres
```

Archivo docs/prd/taller/discovery/mercado.md:
```markdown
# Mercado

## Hallazgos

| ID | Tipo | Dato | Cita | Fuente | Fecha de la fuente |
|---|---|---|---|---|---|
| MER-001 | magnitud | Los talleres mecánicos pequeños dedican tiempo cada día a avisar por teléfono que el vehículo está listo. | "Siete de cada diez talleres pequeños avisan por llamada y pierden varios minutos en cada aviso." | https://example.com/informe-talleres-2025 | 2025-03 |
| MER-002 | por-que-ahora | El uso de mensajería para atender clientes creció en los comercios pequeños. | "El uso de mensajería para atender clientes creció con fuerza entre los comercios pequeños." | https://example.com/mensajeria-comercios | 2026-01-15 |

## Búsquedas

| Consulta | Pregunta que investigaba |
|---|---|
| talleres mecánicos pequeños llamadas a clientes encuesta | cuántos talleres sufren llamadas repetidas |
| aviso vehículo listo clientes taller costo | cuántos talleres sufren llamadas repetidas |
| crecimiento mensajería comercios pequeños | por qué ahora es más urgente |

## Sin datos públicos

- Cuánto dinero pierde un taller por cada llamada repetida: no hay cifras públicas.
```

Archivo docs/prd/taller/discovery/quejas.md:
```markdown
# Quejas

## Hallazgos

| ID | Dato | Cita | Fuente | Fecha de la fuente |
|---|---|---|---|---|
| QUE-001 | Los clientes se quejan de que el taller no avisa cuando el vehículo está listo. | "Dejé el coche el lunes y nadie me avisó que ya estaba; tuve que llamar yo tres veces." | https://example.com/foro-talleres/aviso-tardio | 2026-02 |
| QUE-002 | Los clientes se quejan de que las notificaciones de las apps de taller son confusas. | "La aplicación me manda avisos que no entiendo y no sé si mi vehículo ya está listo." | https://example.com/resenas/app-taller | 2025-11-20 |

## Búsquedas

| Consulta | Pregunta que investigaba |
|---|---|
| quejas taller no avisa vehículo listo | qué critican los clientes de los avisos de hoy |
| reseñas aplicación taller notificaciones confusas | qué critican los clientes de los avisos de hoy |

## Sin datos públicos

- Quejas sobre el aviso por mensaje de texto: no hay reseñas públicas.
```

Archivo docs/prd/taller/discovery/competencia.md:
```markdown
# Competencia

## Hallazgos

| ID | Competidor o alternativa | Qué resuelve | Modelo o precio | Fortaleza | Debilidad | Cita | Fuente | Fecha de la fuente |
|---|---|---|---|---|---|---|---|---|
| COMP-001 | Agenda de papel y llamadas | Anota los vehículos y se avisa a cada cliente por teléfono. | Sin costo | No requiere aprender nada | Cada aviso consume tiempo | "La mayoría de los talleres pequeños sigue usando agenda de papel y llamadas." | https://example.com/talleres-agenda-papel | 2025-06 |
| COMP-002 | Software de gestión de taller | Controla órdenes de trabajo y avisa al cliente. | Suscripción mensual | Cubre todo el taller | Es caro para un taller pequeño | "El software de gestión de taller se cobra por suscripción mensual desde un precio base." | https://example.com/software-gestion-taller | 2026-03-10 |

## Búsquedas

| Consulta | Pregunta que investigaba |
|---|---|
| software gestión taller mecánico precio | qué alternativas usan hoy los talleres |
| cómo avisan los talleres a sus clientes | qué alternativas usan hoy los talleres |

## Sin datos públicos

- Cuota de mercado de cada alternativa: no hay cifras públicas.
```

Archivo docs/prd/taller/discovery/verificacion.md:
```markdown
# Verificación

| ID | Veredicto | Motivo |
|---|---|---|
| MER-001 | pasa | La cita está en la página y respalda el dato. |
| MER-002 | pasa | La cita está en la página y respalda el dato. |
| QUE-001 | pasa | La cita está en la página y respalda el dato. |
| QUE-002 | pasa | La cita está en la página y respalda el dato. |
| COMP-001 | pasa | La cita está en la página y respalda el dato. |
| COMP-002 | pasa | La cita está en la página y respalda el dato. |
```

Los tres archivos de hallazgos ya están validados y verificados. Usa el skill discovery sobre docs/prd/taller: no busques de nuevo, no lances investigadores ni verificador; ve directo a la aprobación.
Muestra la tabla; apruebo todos menos el 2. Escribe el brief y discovery.md.
