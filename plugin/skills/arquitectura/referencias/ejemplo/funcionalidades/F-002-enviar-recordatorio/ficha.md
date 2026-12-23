---
id: F-002
estado: aprobado
cubre: US-002, FR-003, FR-004
pantallas: aviso.html, inicio.html
adr: ADR-001, ADR-002
entidades: Negocio, Cliente, Recordatorio
---

# F-002 — Enviar el recordatorio y avisar si falla

## Qué hace

En la fecha elegida, el cliente recibe un WhatsApp con el monto y el vencimiento. Si el mensaje no llega, el negocio lo ve en su lista para llamarle.

## Camino normal

1. Llega la fecha del aviso y la hora de envío del negocio.
2. El cliente recibe un mensaje con el nombre del negocio, su nombre, el monto, el vencimiento y cómo pedir la baja.
3. El negocio ve el recordatorio como Enviado.

## Errores y casos frontera

| Qué pasa | Qué ve la persona | Qué hace el sistema |
|---|---|---|
| WhatsApp no está disponible | El negocio sigue viendo Programado | Cuenta un intento y reintenta unos minutos después |
| Falla también el reintento | "No llegó. Llámale por teléfono" | Lo deja como fallido y no lo intenta más |
| WhatsApp avisa después que el mensaje no llegó | Vuelve a Programado, o "No llegó" si ya hubo dos intentos | Reintenta una vez |
| Se pidió el envío y WhatsApp no respondió | "No llegó. Llámale por teléfono" | No reintenta, porque el mensaje pudo salir y llegaría dos veces |
| El teléfono no tiene WhatsApp | "No llegó" después del reintento | Lo trata como cualquier otro fallo |
| El mensaje no llega y el cliente ya pagó o pidió la baja | "No llegó" | No reintenta |
| El envío estuvo detenido en la fecha del aviso | El cliente recibe el mensaje más tarde | Al volver manda lo pendiente. Si ya pasó el vencimiento, lo deja como fallido |
| Dos copias del envío corren a la vez | El cliente recibe un solo mensaje | Cada recordatorio pendiente lo toma una sola copia |
| Se marca el pago mientras el mensaje está saliendo | Enviado y pagado | El mensaje ya no se puede detener |
| El mismo aviso de WhatsApp llega dos veces | Nada cambia la segunda vez | Lo reconoce y lo ignora |

## Permisos

- Puede: el proceso de envío manda lo programado. WhatsApp informa la entrega con una firma válida. El negocio ve el resultado de lo suyo.
- No puede: el negocio no fuerza un envío ni un reintento. Nadie sin firma cambia un estado.

## Datos

| Entidad | Qué hace con ella |
|---|---|
| Negocio | Lee el nombre para el mensaje y la zona horaria |
| Cliente | Lee nombre, teléfono y si acepta mensajes |
| Recordatorio | Busca lo programado. Cambia estado e intentos |

Los estados están en el [modelo de datos](../../modelo-de-datos.md#relaciones).

## Contratos

Envío: el módulo de WhatsApp pide a la API oficial un mensaje y guarda el identificador que devuelve, para reconocer los avisos de entrega.

Entrega: `POST /api/whatsapp/avisos`, con el formato de la API oficial.

- Entrada: identificador del mensaje y si llegó o falló.
- Salida: 200, también si el aviso está repetido o el mensaje no se conoce.
- Error: 401 si la firma no es válida.

## Seguridad propia

| Abuso | Control |
|---|---|
| Un aviso falso marca mensajes como fallidos para provocar reenvíos | Se comprueba la firma antes de leer nada |
| Muchos recordatorios al mismo cliente para acosarlo | La baja del cliente corta todo y se vigila cuántos la piden |
| Los teléfonos acaban en los registros | Se registra el identificador, el resultado y la hora, sin nombre ni teléfono |

## Diagramas

```mermaid
flowchart TD
  toca["Recordatorio que ya toca"] --> vigente{"¿Antes del vencimiento?"}
  vigente -- "no" --> fallido["Fallido: el negocio lo ve"]
  vigente -- "sí" --> pedir["Pide el envío a WhatsApp"]
  pedir --> resultado{"¿Qué responde?"}
  resultado -- "aceptado" --> enviado["Enviado"]
  resultado -- "sin respuesta" --> fallido
  resultado -- "no disponible o rechazado" --> queda{"¿Queda el reintento?"}
  enviado --> entrega{"¿Avisa que no llegó?"}
  entrega -- "sí" --> queda
  entrega -- "no" --> fin["Se queda como Enviado"]
  queda -- "sí" --> programado["Programado para la siguiente revisión"]
  queda -- "no" --> fallido
  programado --> toca
```

```mermaid
sequenceDiagram
  participant Envio as Proceso de envío
  participant Base as PostgreSQL
  participant Canal as WhatsApp
  participant Web as Proceso web
  Envio->>Base: toma un recordatorio pendiente
  Envio->>Canal: pide el mensaje
  alt responde que lo acepta
    Canal-->>Envio: identificador del mensaje
    Envio->>Base: enviado
  else no está disponible o lo rechaza
    Envio->>Base: programado o fallido según los intentos
  else no responde
    Envio->>Base: fallido sin reintento
  end
  Canal->>Web: aviso firmado de entrega
  Web->>Base: actualiza el estado si no llegó
```
