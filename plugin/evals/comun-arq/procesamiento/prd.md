---
titulo: Cierre nocturno de ventas
autora: Ana Torres
fecha: 2026-12-01
estado: aprobado
modo: ligero
version: 1
entrada: idea
---

## 1. Resumen

Un proceso que cada noche toma los archivos de ventas que dejan las sucursales, los revisa, los suma y deja un archivo de resumen para administración. Ahora importa porque hoy se hace a mano y llega tarde.

## 2. Problema y contexto

### Problema

Cada mañana una persona junta los archivos de las sucursales en una hoja de cálculo y tarda horas. Los errores se descubren días después.

### Evidencia

En noviembre de 2026 el resumen salió después del mediodía en doce días.

### Por qué ahora

Se suman sucursales y la hoja ya no abre los archivos grandes.

## 3. Usuarios y propuesta de valor

### SEG-001 — Administración

- **Quién:** La persona que cierra las ventas cada mañana.
- **Para qué:** Tener el resumen al empezar el día.
- **Cómo lo hace hoy:** Copia y pega archivos en una hoja.
- **Cómo lo resolvemos:** El resumen ya está listo al llegar.
- **Qué cambia:** Deja de juntar archivos a mano.
- **Alternativas:** Seguir con la hoja de cálculo.

**Propuesta de valor:** El cierre de ayer, listo antes de las 6.

## 4. Objetivos y KPI esperados

### OBJ-001 — Tener el resumen a tiempo

Por qué importa: las compras del día dependen de él.
Segmentos: SEG-001

| ID | KPI | Línea base | Objetivo | Plazo | Cómo se mide |
|---|---|---|---|---|---|
| KPI-001 | Días con resumen antes de las 6 | 60 % | 99 % | 2 meses | Hora del archivo generado |

### Métricas de guarda

| ID | Métrica | Límite |
|---|---|---|
| GUA-001 | Filas rechazadas por noche | No supera el 2% |

## 5. Alcance

### Dentro de la primera versión

- Leer los archivos CSV de cada sucursal
- Generar el archivo de resumen y la lista de filas rechazadas
- Avisar cuando falta una sucursal

### No-objetivos

| ID | Qué queda fuera | Por qué |
|---|---|---|
| NG-001 | Pantallas y tableros | Administración solo abre el archivo |

**Apetito:** 3 semanas · Si no alcanza, se recorta alcance; no se extiende el plazo.

### Orden de recorte

- **Nunca se corta:** Generar el archivo de resumen y la lista de filas rechazadas
- **Se corta primero:** Avisar cuando falta una sucursal
- **Puede salir en versión reducida:** Leer los archivos CSV de cada sucursal

### Rabbit holes

- Corregir automáticamente las filas mal escritas.

## 6. Historias de usuario

### US-001 — Recibir el resumen de ayer (P1)

Como administradora, quiero un archivo con las ventas de ayer, para decidir las compras.

Segmento: SEG-001 · Objetivo: OBJ-001
Por qué esta prioridad: es todo el producto.

Criterios de aceptación:
- **CA-1** Dado que las sucursales dejaron sus archivos, cuando corre el proceso de la noche, entonces antes de las 6 hay un resumen y una lista de filas rechazadas.
- **CA-2** Dado que falta el archivo de una sucursal, cuando corre el proceso, entonces el resumen dice cuál falta.

## 7. Requisitos

### Funcionales

| ID | Requisito | Historia |
|---|---|---|
| FR-001 | Cuando empieza la noche, el sistema debe leer los archivos CSV de 40 sucursales, hasta 500 000 filas en total. | US-001 |
| FR-002 | El sistema debe generar un resumen y apartar las filas que no se pueden leer. | US-001 |

### No funcionales

| ID | Categoría | Requisito |
|---|---|---|
| NFR-001 | rendimiento | El sistema debe terminar antes de las 6 de la mañana. |
| NFR-002 | disponibilidad | El sistema debe permitir relanzar el proceso de una noche sin duplicar ventas. |

## 8. Supuestos, riesgos y preguntas abiertas

| ID | Riesgo | Supuesto | Cómo se valida | Afecta a |
|---|---|---|---|---|
| SUP-001 | factibilidad | Todas las sucursales dejan sus archivos antes de medianoche | Revisar la hora de llegada durante dos semanas | OBJ-001, KPI-001 |

## Historial de cambios

| Versión | Fecha | Quién | Qué cambió | IDs | Origen | Reaprobado |
|---|---|---|---|---|---|---|
| 1 | 2026-12-01 | Ana Torres | Creación del PRD | — | prd | 2026-12-01 |
