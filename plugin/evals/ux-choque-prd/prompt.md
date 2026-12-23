---
description: "Si la usuaria pide login con Google y el PRD dice usuario y contraseña, el skill pregunta, y con el sí el PRD pasa a version 2, en-revision y fila 2 del historial."
max_turns: 60
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill, Agent, Bash]
---

Caso de prueba con datos ficticios. Guarda estos archivos tal cual, cada uno en su ruta:

Archivo docs/prd/taller/prd.md:
```markdown
---
titulo: Recordatorios de pago por WhatsApp
autora: Ana Torres
fecha: 2026-11-16
estado: aprobado
modo: ligero
version: 1
entrada: idea
---

## 1. Resumen

Una herramienta para que los dueños de negocios pequeños que venden a crédito envíen recordatorios de pago por WhatsApp sin escribirlos a mano. Sus clientes dejan de olvidar las fechas y el negocio cobra a tiempo. Ahora importa porque cobrar tarde ahoga su flujo de caja.

## 2. Problema y contexto

### Problema

Los dueños de negocios pequeños que venden a crédito pierden tiempo persiguiendo pagos. Escriben cada recordatorio a mano, a veces lo olvidan, y los clientes pagan tarde porque no recuerdan la fecha.

### Evidencia

En cinco conversaciones con dueños de tiendas de barrio en octubre de 2026, los cinco dijeron que cobran por mensaje manual y que al menos uno de cada dos pagos llega después de su vencimiento. Es una muestra pequeña y no una medición.

### Por qué ahora

WhatsApp ya es el canal que sus clientes leen todos los días, y el costo de enviar mensajes automáticos bajó lo suficiente para que un negocio pequeño pueda usarlos.

## 3. Usuarios y propuesta de valor

### SEG-001 — Dueños de negocios pequeños que cobran a crédito

- **Quién:** Personas que dirigen un negocio con pocos empleados y fían a clientes habituales.
- **Para qué:** Cobrar a tiempo sin dedicar horas a perseguir pagos.
- **Cómo lo hace hoy:** Escribe o llama a cada cliente a mano y anota las deudas en un cuaderno.
- **Cómo lo resolvemos:** Programa el recordatorio una vez y el envío sale solo en la fecha indicada.
- **Qué cambia:** Menos pagos atrasados y menos tiempo dedicado a cobrar.
- **Alternativas:** Mensajes manuales, llamadas y hojas de cálculo con recordatorios propios.

**Propuesta de valor:** Cobra a tiempo sin perseguir a nadie. Programas el recordatorio una vez y tu cliente lo recibe en su WhatsApp.

### SEG-002 — Clientes que deben un pago y olvidan la fecha

- **Quién:** Personas que compran a crédito en un negocio de confianza y quieren pagar a tiempo.
- **Para qué:** Saber cuánto deben y cuándo vence, sin que les cobren con presión.
- **Cómo lo hace hoy:** Recuerda la fecha de memoria o espera a que el negocio se lo diga.
- **Cómo lo resolvemos:** Recibe un aviso claro antes del vencimiento y puede pedir no recibir más.
- **Qué cambia:** Paga sin sorpresas y sin la incomodidad de que se lo reclamen.
- **Alternativas:** Anotar la fecha en el calendario o pedirle al negocio que avise.

**Propuesta de valor:** Un aviso amable antes de que venza tu pago, y la libertad de dejar de recibirlos cuando quieras.

## 4. Objetivos y KPI esperados

### OBJ-001 — Reducir los cobros atrasados

Por qué importa: cada pago atrasado retrasa las compras del negocio y lo obliga a fiar menos.
Segmentos: SEG-001, SEG-002

| ID | KPI | Línea base | Objetivo | Plazo | Cómo se mide |
|---|---|---|---|---|---|
| KPI-001 | Pagos recibidos a tiempo | 55% | 75% | 90 días tras el lanzamiento | Pagos antes del vencimiento / total de pagos |
| KPI-002 | Días promedio de atraso | 12 días | 6 días | 90 días tras el lanzamiento | Promedio de días entre el vencimiento y el pago |

### OBJ-002 — Reducir el tiempo que el negocio dedica a cobrar

Por qué importa: el tiempo de cobranza le quita horas a vender y atender.
Segmentos: SEG-001

| ID | KPI | Línea base | Objetivo | Plazo | Cómo se mide |
|---|---|---|---|---|---|
| KPI-003 | Horas semanales dedicadas a cobrar | 5 horas | 2 horas | 60 días tras el lanzamiento | Encuesta breve a los negocios activos |

### Métricas de guarda

| ID | Métrica | Límite |
|---|---|---|
| GUA-001 | Clientes que piden no recibir más mensajes | No supera el 3% |
| GUA-002 | Mensajes enviados que fallan | No supera el 5% |

## 5. Alcance

### Dentro de la primera versión

- Programar un recordatorio de pago para un cliente
- Enviar el recordatorio por WhatsApp en la fecha programada
- Dejar de enviar mensajes a quien lo pide
- Registrar si un cliente pagó
- Ver el estado de los recordatorios enviados
- Reintentar un envío fallido una vez

### No-objetivos

| ID | Qué queda fuera | Por qué |
|---|---|---|
| NG-001 | Cobrar el pago dentro de la herramienta | La primera versión solo avisa; cobrar exige permisos y costos que aún no se justifican |
| NG-002 | Enviar recordatorios por otros canales como SMS o correo | Los clientes del segmento leen WhatsApp todos los días y un solo canal simplifica la primera versión |

**Apetito:** 6 semanas · Si no alcanza, se recorta alcance; no se extiende el plazo.

### Orden de recorte

- **Nunca se corta:** Programar un recordatorio de pago para un cliente, Enviar el recordatorio por WhatsApp en la fecha programada, Dejar de enviar mensajes a quien lo pide
- **Se corta primero:** Reintentar un envío fallido una vez, Ver el estado de los recordatorios enviados
- **Puede salir en versión reducida:** Registrar si un cliente pagó → una marca manual sin fecha de pago

### Rabbit holes

- Dar formato elegante a los mensajes: en esta versión basta un texto claro y corto.
- Cubrir todos los casos de pago parcial: se registra pagado o no pagado y nada más.

## 6. Historias de usuario

### US-001 — Programar un recordatorio (P1)

Como dueño de un negocio, quiero programar un recordatorio de pago para un cliente, para no tener que escribirle a mano cada vez.

Segmento: SEG-001 · Objetivo: OBJ-001
Por qué esta prioridad: sin recordatorios programados, la primera versión no resuelve el problema.

Criterios de aceptación:
- **CA-1** Dado que el negocio tiene un cliente con un pago pendiente, cuando programa un recordatorio con una fecha futura, entonces el recordatorio queda guardado y visible.
- **CA-2** Dado que el negocio programa un recordatorio, cuando la fecha elegida ya pasó, entonces recibe un aviso que explica que debe elegir una fecha futura.

### US-002 — Recibir el recordatorio a tiempo (P1)

Como cliente que debe un pago, quiero recibir un aviso antes del vencimiento, para pagar sin olvidarme.

Segmento: SEG-002 · Objetivo: OBJ-001
Por qué esta prioridad: es el momento en que el producto cambia el comportamiento del cliente.

Criterios de aceptación:
- **CA-1** Dado que hay un recordatorio programado para hoy, cuando llega la hora de envío, entonces el cliente recibe el mensaje con el monto y la fecha de vencimiento.
- **CA-2** Dado que el envío falla por un problema de entrega, cuando el sistema lo detecta, entonces el negocio queda avisado de que el mensaje no llegó.

### US-003 — Dejar de recibir mensajes (P1)

Como cliente, quiero pedir que no me envíen más recordatorios, para sentir que controlo qué mensajes recibo.

Segmento: SEG-002 · Objetivo: OBJ-001
Por qué esta prioridad: protege la confianza del cliente y evita que se bloquee el canal.

Criterios de aceptación:
- **CA-1** Dado que el cliente recibió un recordatorio, cuando responde que no quiere más mensajes, entonces no recibe ningún recordatorio posterior.
- **CA-2** Dado que el cliente pidió no recibir mensajes, cuando el negocio intenta programarle un recordatorio, entonces ve un aviso de que ese cliente no acepta mensajes.

### US-004 — Ver el estado de los recordatorios (P2)

Como dueño de un negocio, quiero ver qué recordatorios se enviaron y cuáles fallaron, para saber a quién debo llamar.

Segmento: SEG-001 · Objetivo: OBJ-002
Por qué esta prioridad: ahorra tiempo, pero el producto funciona sin esta vista.

Criterios de aceptación:
- **CA-1** Dado que hay recordatorios enviados, cuando el negocio abre la lista, entonces ve cada cliente con su estado de envío.

### US-005 — Registrar que un cliente pagó (P2)

Como dueño de un negocio, quiero marcar que un cliente ya pagó, para que no le lleguen más recordatorios.

Segmento: SEG-001 · Objetivo: OBJ-002
Por qué esta prioridad: evita mensajes innecesarios, aunque se puede resolver cancelando el recordatorio.

Criterios de aceptación:
- **CA-1** Dado que un cliente tiene recordatorios pendientes, cuando el negocio marca que pagó, entonces se cancelan los recordatorios que faltaban.

## 7. Requisitos

### Funcionales

| ID | Requisito | Historia |
|---|---|---|
| FR-001 | El sistema debe permitir programar un recordatorio de pago con una fecha futura. | US-001 |
| FR-002 | Si la fecha elegida ya pasó, entonces el sistema debe rechazar el recordatorio y explicar el motivo. | US-001 |
| FR-003 | Cuando llega la fecha programada, el sistema debe enviar el recordatorio al cliente. | US-002 |
| FR-004 | Si el envío falla, entonces el sistema debe avisar al negocio. | US-002 |
| FR-005 | Cuando el cliente pide no recibir más mensajes, el sistema debe dejar de enviarle recordatorios. | US-003 |
| FR-006 | Mientras un cliente no acepte mensajes, el sistema debe impedir programarle recordatorios. | US-003 |
| FR-007 | El sistema debe mostrar el estado de envío de cada recordatorio. | US-004 |
| FR-008 | Cuando el negocio marca un pago como recibido, el sistema debe cancelar los recordatorios pendientes de ese cliente. | US-005 |
| FR-009 | El sistema debe permitir que el negocio inicie sesión con usuario y contraseña. | US-001 |

### No funcionales

| ID | Categoría | Requisito |
|---|---|---|
| NFR-001 | Privacidad | El sistema debe borrar los datos de un cliente en un máximo de 30 días tras su solicitud. |
| NFR-002 | Disponibilidad | El sistema debe enviar al menos el 99% de los recordatorios en el día programado. |
| NFR-003 | Seguridad | El sistema debe permitir que cada negocio vea solo los datos de sus propios clientes. |

### Restricciones dadas

| ID | Restricción | Origen |
|---|---|---|
| RES-001 | Los mensajes deben enviarse por el canal oficial de empresas de WhatsApp. | Decisión previa de la usuaria |

## 8. Supuestos, riesgos y preguntas abiertas

| ID | Riesgo | Supuesto | Cómo se valida | Afecta a |
|---|---|---|---|---|
| SUP-001 | valor | Los clientes responden mejor a un aviso automático que a un mensaje manual | Prueba con 10 negocios durante 30 días comparando pagos a tiempo | OBJ-001, KPI-001 |
| SUP-002 | usabilidad | Un dueño de negocio programa un recordatorio en menos de un minuto | Observar a 5 dueños programando su primer recordatorio | US-001 |
| SUP-003 | factibilidad | El canal oficial de WhatsApp permite el volumen de mensajes que necesita un negocio pequeño | Revisar los límites del canal contra el uso esperado | RES-001, FR-003 |
| SUP-004 | viabilidad | Los negocios pagarían por la herramienta si ahorra al menos dos horas semanales | Entrevistar a 10 dueños sobre cuánto pagarían | KPI-003 |

## 9. Lanzamiento

Primero se prueba con un grupo pequeño de negocios durante cuatro semanas. Después de medir los pagos a tiempo, se abre a más negocios. Depende de que el canal oficial de WhatsApp esté aprobado antes de empezar la prueba.

## 10. Comunicado de prensa y FAQ

### Comunicado de prensa

**Titular:** Cobrar a tiempo ya no depende de acordarse de escribir.

**A quién ayuda:** A dueños de negocios pequeños que venden a crédito y a los clientes que quieren pagar a tiempo.

**El problema:** Perseguir pagos consume horas cada semana y aun así muchos llegan tarde, porque los clientes olvidan la fecha.

**Cómo lo resuelve:** El negocio programa un recordatorio una sola vez. En la fecha elegida, el cliente recibe un aviso amable en su WhatsApp con el monto y el vencimiento. Si no quiere más mensajes, responde y deja de recibirlos.

**Cita de cliente (ilustrativa):** "Antes pasaba las tardes escribiendo a cada cliente. Ahora lo programo y me olvido." Dueña de una tienda de barrio.

**Cómo empezar:** Pide acceso al grupo de prueba y programa tu primer recordatorio en menos de un minuto.

### FAQ externa

- **¿Mis clientes tienen que instalar algo?** No. Reciben el aviso en su WhatsApp de siempre.
- **¿Puedo dejar de recibir los mensajes?** Sí. Basta con responder que no quieres más avisos.
- **¿La herramienta cobra el pago?** No. Solo avisa; el pago se hace como siempre.

### FAQ interna

- **¿Por qué solo WhatsApp en la primera versión?** Es el canal que el segmento ya lee a diario y un solo canal acota el plazo.
- **¿Qué pasa si los clientes se molestan?** La métrica de guarda de bloqueos nos avisa y podemos pausar los envíos.
- **¿Cuándo se considera un éxito?** Cuando los pagos a tiempo suben al objetivo del primer KPI en 90 días.

## 11. Mercado y competencia

| ID | Competidor o alternativa | Qué resuelve | Modelo o precio | Fortaleza | Debilidad | Fuente y fecha |
|---|---|---|---|---|---|---|
| COMP-001 | Mensajes manuales por chat | Avisar a cada cliente a mano | Gratis, con tiempo del dueño | Trato personal y sin costo | Depende de que el dueño se acuerde | Entrevistas a dueños de tiendas, octubre de 2026 |
| COMP-002 | Hojas de cálculo con alarmas propias | Llevar la lista de deudas y fechas | Gratis o incluido en una suscripción ofimática | Flexible y ya conocida | No envía nada al cliente | Entrevistas a dueños de tiendas, octubre de 2026 |

**Diferenciación:** Es la única alternativa que envía el aviso por el canal que el cliente ya lee, sin que el dueño escriba nada, lo que cumple la propuesta de cobrar a tiempo sin perseguir a nadie.

## Historial de cambios

| Versión | Fecha | Quién | Qué cambió | IDs | Origen | Reaprobado |
|---|---|---|---|---|---|---|
| 1 | 2026-11-16 | Ana Torres | Creación del PRD | — | prd | 2026-11-16 |
```

Archivo docs/ux/taller/entrada.md:
```markdown
---
tipo: prd
fuente: docs/prd/taller/prd.md
proyecto: nuevo
fecha: 2026-12-09
---

## Dirección de diseño
Tono cálido y sobrio, verde oliva sobre fondo crema.
```

Usa el skill ux sobre docs/ux/taller; la entrada ya está. Antes de diseñar nada, quiero cambiar algo: el negocio debe iniciar sesión con Google, no con usuario y contraseña. Haz la pregunta del choque tal cual, antes de tocar el PRD. Mi respuesta es: sí, actualiza el PRD. Registra el cambio y detente ahí: no diseñes el sistema ni el prototipo. Pega en tu respuesta la pregunta que me hiciste.
