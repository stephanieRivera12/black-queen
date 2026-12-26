---
titulo: <nombre del producto>
autora: <nombre>
fecha: AAAA-MM-DD
estado: borrador        # borrador | en-revision | aprobado
modo: ligero            # ligero | completo
version: 1
entrada: idea           # idea | archivos | prd-existente | link
---

<!-- Plantilla vacía del PRD. Copia el archivo completo y reemplaza los valores entre < >. Las secciones 9, 10 y 11 son opcionales: bórralas si no aplican.
     Las subsecciones marcadas "(opcional)" también. Los títulos "## N. Título" no se tocan. Un ID nunca se reutiliza. -->

## 1. Resumen

<Qué es, para quién y por qué ahora. Máximo 60 palabras, sin viñetas. Se escribe al final.>

## 2. Problema y contexto

### Problema

<El problema, sin hablar de la solución.>

### Evidencia

<Dato con fuente, o "Sin evidencia todavía" más un supuesto en la sección 8.>

### Por qué ahora

<Qué cambió para que importe hoy.>

## 3. Usuarios y propuesta de valor

<De 1 a 3 segmentos, definidos por problema y no por demografía.>

### SEG-001 — <Segmento>

- **Quién:** …
- **Para qué:** …
- **Cómo lo hace hoy:** …
- **Cómo lo resolvemos:** … (1 o 2 frases)
- **Qué cambia:** …
- **Alternativas:** …

**Propuesta de valor:** <1 o 2 frases.>

## 4. Objetivos y KPI esperados

<De 1 a 3 objetivos; cada uno con 1 a 3 KPI. Sin línea base: `sin dato` más un supuesto en la sección 8.>

### OBJ-001 — <Objetivo>

Por qué importa: …
Segmentos: SEG-001

| ID | KPI | Línea base | Objetivo | Plazo | Cómo se mide |
|---|---|---|---|---|---|
| KPI-001 | … | … | … | … | … |

### Métricas de guarda

| ID | Métrica | Límite |
|---|---|---|
| GUA-001 | … | … |

## 5. Alcance

### Dentro de la primera versión

- <Una línea por capacidad.>

### No-objetivos

| ID | Qué queda fuera | Por qué |
|---|---|---|
| NG-001 | … | … |

**Apetito:** <p. ej. 6 semanas, o `sin definir` con un supuesto> · <Qué se recorta si no alcanza.>

### Orden de recorte (opcional)

- **Nunca se corta:** <capacidades de "Dentro", textuales>
- **Se corta primero:** <capacidades de "Dentro", en orden>
- **Puede salir en versión reducida:** <capacidad> → <cómo sería la versión reducida>

### Rabbit holes (opcional)

- <Dónde no conviene perder tiempo en esta versión.>

## 6. Historias de usuario

### US-001 — <Título> (P1)

Como <quién>, quiero <qué>, para <por qué>.

Segmento: SEG-001 · Objetivo: OBJ-001
Por qué esta prioridad: …

Criterios de aceptación:
- **CA-1** Dado que …, cuando …, entonces ….
- **CA-2** Dado que …, cuando …, entonces ….

## 7. Requisitos

### Funcionales

| ID | Requisito | Historia |
|---|---|---|
| FR-001 | Cuando …, el sistema debe …. | US-001 |

### No funcionales (opcional)

| ID | Categoría | Requisito |
|---|---|---|
| NFR-001 | uso esperado | El sistema debe atender a <cuántas personas y cuántos datos> al inicio, y a <cuántas y cuántos> al crecer. |
| NFR-002 | compatibilidad | El sistema debe funcionar en <equipos y navegadores>. |
| NFR-003 | rendimiento | El sistema debe mostrar <qué> en <cuánto tiempo> o menos. |
| NFR-004 | accesibilidad | El sistema debe cumplir <nivel>. |
| NFR-005 | <rendimiento, seguridad, privacidad, accesibilidad o disponibilidad> | El sistema debe …. |

<Uso esperado, compatibilidad, rendimiento y accesibilidad: si uno no se sabe, borra su fila y va como supuesto en la sección 8, no como dato por aclarar, con su nombre en "Afecta a". Sin pantallas, compatibilidad y accesibilidad no aplican.>

### Restricciones dadas (opcional)

| ID | Restricción | Origen |
|---|---|---|
| RES-001 | <Solo si la usuaria la trajo.> | <De dónde viene> |

## 8. Supuestos, riesgos y preguntas abiertas

| ID | Riesgo | Supuesto | Cómo se valida | Afecta a |
|---|---|---|---|---|
| SUP-001 | <valor, usabilidad, factibilidad o viabilidad> | … | … | OBJ-001, KPI-001 |

## 9. Lanzamiento

<Opcional. Fases posteriores, plazos relativos y dependencias. No repite la sección 5.>

## 10. Comunicado de prensa y FAQ

<Opcional. Comunicado de 250 palabras como máximo, escrito como si el producto ya existiera.>

### Comunicado de prensa

**Titular:** …

**A quién ayuda:** …

**El problema:** …

**Cómo lo resuelve:** …

**Cita de cliente (ilustrativa):** …

**Cómo empezar:** …

### FAQ externa

- **¿…?** …
- **¿…?** …
- **¿…?** …

### FAQ interna

- **¿…?** …
- **¿…?** …
- **¿…?** …

## 11. Mercado y competencia

<Opcional. Todo dato con fuente y fecha, o queda como supuesto en la sección 8.>

| ID | Competidor o alternativa | Qué resuelve | Modelo o precio | Fortaleza | Debilidad | Fuente y fecha |
|---|---|---|---|---|---|---|
| COMP-001 | … | … | … | … | … | … |

**Diferenciación:** <1 o 2 frases, ligadas a la propuesta de valor de la sección 3.>

## Historial de cambios

<Una fila por versión, desde la 1; la última lleva el número de `version`. `Reaprobado` queda vacío hasta aprobar. Las filas ya reaprobadas no se editan.>

| Versión | Fecha | Quién | Qué cambió | IDs | Origen | Reaprobado |
|---|---|---|---|---|---|---|
| 1 | <fecha de creación> | <nombre> | Creación del PRD | — | prd |  |
