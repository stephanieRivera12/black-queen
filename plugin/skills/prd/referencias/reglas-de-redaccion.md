# Reglas de redacción

Una regla de juicio por cada fila de la columna "Revisor" del spec. El redactor las sigue al escribir; el revisor las usa como lista de control. La forma (columnas, IDs, conteos) la comprueba el script, no estas reglas.

### Sección 1 — Dice qué, para quién y por qué ahora
- **Bueno:** "Una herramienta para que los dueños de negocios pequeños que venden a crédito envíen recordatorios de pago por WhatsApp sin escribirlos a mano. Ahora importa porque cobrar tarde ahoga su flujo de caja."
- **Malo:** "Un sistema innovador y escalable que revoluciona la gestión de cobros." No dice para quién ni por qué ahora.

### Sección 2 — El problema no esconde una solución; la evidencia tiene fuente o es supuesto
- **Bueno:** "Los dueños pierden tiempo persiguiendo pagos y los clientes pagan tarde porque olvidan la fecha." Evidencia: "cinco conversaciones en octubre de 2026".
- **Malo:** "No existe una app que envíe recordatorios automáticos." Es una solución disfrazada. Evidencia: "Todos lo necesitan." Sin fuente y sin supuesto.

### Sección 3 — El segmento se define por un problema
- **Bueno:** "Dueños de negocios pequeños que cobran a crédito."
- **Malo:** "Mujeres de 25 a 45 años." Es demografía; no dice qué problema comparten.

### Sección 4 — El KPI mide un resultado y lo que promete "Qué cambia"; objetivo y plazo razonables
- **Bueno:** KPI "Pagos recibidos a tiempo", de 55% a 75% en "90 días tras el lanzamiento".
- **Malo:** KPI "Lanzar la herramienta en marzo". Mide una entrega, no un resultado. También es malo pasar de 55% a 99% en una semana.

### Sección 5 — Los no-objetivos son cosas que alguien esperaría; ninguna historia los contradice
- **Bueno:** NG "Cobrar el pago dentro de la herramienta", con su porqué.
- **Malo:** NG "Construir un reactor nuclear": nadie lo esperaba. O un NG "Enviar por SMS" mientras una historia pide enviar por SMS.

### Sección 6 — Las P1 se prueban solas y tienen caso de error; sin interfaz; INVEST
- **Bueno:** "Como cliente, quiero pedir que no me envíen más recordatorios, para sentir que controlo qué mensajes recibo." Un criterio cubre qué pasa si el negocio intenta escribirle después.
- **Malo:** "Como dueño, quiero un botón azul arriba a la derecha que abra un menú." Describe interfaz, no una necesidad. Una P1 sin caso de error, o que depende de otra historia, no se prueba sola.

### Sección 7 — Sin tecnología ni repetición de criterios; un comportamiento por requisito; umbrales medibles
- **Bueno:** "El sistema debe enviar al menos el 99% de los recordatorios en el día programado."
- **Malo:** "El sistema debe guardar los recordatorios en PostgreSQL y enviarlos rápido." Nombra tecnología, junta dos comportamientos y "rápido" no se mide.
- **Malo (repite criterios):** "Cuando el cliente pulsa el botón, entonces ve el calendario con ese horario." Copia un criterio de aceptación de la historia; el requisito debe decir el comportamiento del sistema una sola vez.

### Sección 8 — Supuestos importantes que faltan en alguno de los cuatro riesgos
- **Bueno:** supuestos de valor, usabilidad, factibilidad y viabilidad, cada uno con su forma de validarse.
- **Malo:** tres supuestos, todos de factibilidad. Nadie cuestionó si a alguien le importa ni si pagaría.

### Sección 5 (apetito y recorte) — El orden de recorte es coherente con las prioridades de las historias
- **Bueno:** "Se corta primero: Ver el estado de los recordatorios", capacidad de una historia P2.
- **Malo:** "Se corta primero: Enviar el recordatorio por WhatsApp", capacidad que exige una historia P1.

### Sección 7 (restricciones) — Cada restricción vino de la usuaria y no la sugirió el agente
- **Bueno:** RES "Los mensajes deben enviarse por el canal oficial de WhatsApp", origen "Decisión previa de la usuaria", y consta en el brief.
- **Malo:** RES "Usar React y Firebase", origen "Recomendación". Nadie lo pidió; el agente nunca sugiere tecnología.

### Sección 7 (uso, equipos, velocidad y accesibilidad) — Cada dato es un `NFR-` medible o un supuesto que lo nombra
- **Bueno:** NFR Uso esperado "El sistema debe atender a 50 negocios y 2.000 recordatorios al mes al inicio, y a 500 negocios y 20.000 recordatorios al mes al crecer". O, si no se sabe, un `SUP-` con `Uso esperado` en "Afecta a".
- **Malo:** "El sistema debe soportar muchos usuarios y ser rápido y accesible en todos los navegadores." Nada se puede medir. También es malo "1.000 personas" si el brief no lo dice.

### Sección 10 — Promete lo mismo que la propuesta de valor y los KPI; sin tecnología
- **Bueno:** "Programas el recordatorio una vez y tu cliente lo recibe en su WhatsApp."
- **Malo:** "Impulsado por inteligencia artificial y una arquitectura de microservicios." Promete algo distinto y nombra tecnología.

### Sección 11 — La diferenciación se conecta con la propuesta de valor
- **Bueno:** "Es la única alternativa que envía el aviso por el canal que el cliente ya lee, sin que el dueño escriba nada."
- **Malo:** "Somos mejores que todos." No se conecta con la propuesta de valor de la sección 3.

## Historial de cambios

Una fila por versión, sin revisor: `Qué cambió` va como "de … a …" con las palabras de la usuaria (por ejemplo, "Login: de usuario y contraseña a login con Google"), no como "Ajustes varios". `Quién` sale de `git config user.name`. `Reaprobado` queda vacío hasta que la usuaria reapruebe, y una fila ya reaprobada no se edita: se agrega una nueva.
