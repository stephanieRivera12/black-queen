---
titulo: Revista Cauce, cultura del barrio
autora: Ana Torres
fecha: 2026-12-01
estado: aprobado
modo: ligero
version: 1
entrada: idea
---

## 1. Resumen

Una revista digital de cultura local. Tres personas publican unas seis notas por semana y la mayoría de quienes las leen llegan desde un buscador. Ahora importa porque la agenda cultural del barrio está dispersa en redes y se pierde.

## 2. Problema y contexto

### Problema

Quien busca qué pasa en el barrio no encuentra un lugar estable donde leerlo, y las notas publicadas en redes dejan de verse a los pocos días.

### Evidencia

En ocho conversaciones de noviembre de 2026, seis personas dijeron que se enteran tarde de las actividades. Es una muestra pequeña y no una medición.

### Por qué ahora

El equipo ya escribe las notas y hoy no tiene dónde publicarlas que sea suyo.

## 3. Usuarios y propuesta de valor

### SEG-001 — Lectores del barrio

- **Quién:** Vecinas y vecinos que buscan actividades y reseñas.
- **Para qué:** Enterarse a tiempo de lo que pasa cerca.
- **Cómo lo hace hoy:** Busca en redes y pregunta a conocidos.
- **Cómo lo resolvemos:** Cada nota tiene su página, que se encuentra desde un buscador.
- **Qué cambia:** Llega antes a las actividades.
- **Alternativas:** Redes sociales y carteles.

**Propuesta de valor:** Lo que pasa en tu barrio, en un lugar que encuentras cuando lo buscas.

## 4. Objetivos y KPI esperados

### OBJ-001 — Que las notas se encuentren y se lean

Por qué importa: sin lectores, la revista no se sostiene.
Segmentos: SEG-001

| ID | KPI | Línea base | Objetivo | Plazo | Cómo se mide |
|---|---|---|---|---|---|
| KPI-001 | Visitas mensuales | 0 | 20 000 | 6 meses | Conteo de páginas vistas sin datos personales |

### Métricas de guarda

| ID | Métrica | Límite |
|---|---|---|
| GUA-001 | Notas publicadas con errores de formato | No supera el 5% |

## 5. Alcance

### Dentro de la primera versión

- Publicar y corregir notas
- Leer notas y la portada
- Corregir una nota publicada

### No-objetivos

| ID | Qué queda fuera | Por qué |
|---|---|---|
| NG-001 | Cuentas y comentarios de lectores | No guardamos datos de quien lee |

**Apetito:** 4 semanas · Si no alcanza, se recorta alcance; no se extiende el plazo.

### Orden de recorte

- **Nunca se corta:** Leer notas y la portada
- **Se corta primero:** Corregir una nota publicada
- **Puede salir en versión reducida:** Publicar y corregir notas → publicar sin vista previa

### Rabbit holes

- Construir un editor visual propio.

## 6. Historias de usuario

### US-001 — Leer una nota desde un buscador (P1)

Como lectora, quiero abrir una nota desde un buscador, para enterarme sin registrarme.

Segmento: SEG-001 · Objetivo: OBJ-001
Por qué esta prioridad: es la forma en que llega casi todo el mundo.

Criterios de aceptación:
- **CA-1** Dado que una nota está publicada, cuando alguien abre su dirección, entonces la lee completa sin registrarse.
- **CA-2** Dado que la dirección no corresponde a ninguna nota, cuando alguien la abre, entonces ve un aviso y el enlace a la portada.

### US-002 — Publicar una nota (P1)

Como editora, quiero publicar una nota, para que el barrio la lea el mismo día.

Segmento: SEG-001 · Objetivo: OBJ-001
Por qué esta prioridad: sin notas no hay revista.

Criterios de aceptación:
- **CA-1** Dado que una editora termina una nota, cuando la publica, entonces aparece en la portada en menos de diez minutos.
- **CA-2** Dado que a la nota le falta el título, cuando la editora intenta publicarla, entonces no se publica y ve qué falta.

## 7. Requisitos

### Funcionales

| ID | Requisito | Historia |
|---|---|---|
| FR-001 | El sistema debe mostrar cada nota publicada en su propia dirección pública. | US-001 |
| FR-002 | Cuando una editora publica una nota, el sistema debe mostrarla en la portada. | US-002 |

### No funcionales

| ID | Categoría | Requisito |
|---|---|---|
| NFR-001 | accesibilidad | El sistema debe permitir que los buscadores indexen cada nota. |
| NFR-002 | rendimiento | El sistema debe mostrar una nota en menos de 2 segundos en un teléfono. |

## 8. Supuestos, riesgos y preguntas abiertas

| ID | Riesgo | Supuesto | Cómo se valida | Afecta a |
|---|---|---|---|---|
| SUP-001 | valor | El barrio lee una revista propia si la encuentra | Medir visitas durante tres meses | OBJ-001, KPI-001 |

## Historial de cambios

| Versión | Fecha | Quién | Qué cambió | IDs | Origen | Reaprobado |
|---|---|---|---|---|---|---|
| 1 | 2026-12-01 | Ana Torres | Creación del PRD | — | prd | 2026-12-01 |
