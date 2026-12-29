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
2. El sistema comprueba que todavía se pueda enviar y lo anota como Enviando.
3. El cliente recibe un mensaje con el nombre del negocio, su nombre, el monto, el vencimiento y cómo pedir la baja.
4. El negocio ve el recordatorio como Enviado.

Antes de cada intento, también del reintento, se comprueba que:

- siga programado;
- el cliente acepte mensajes;
- no tenga un pago registrado. Lo anota el sistema cuando el negocio [marca un pago](../F-005-registrar-pago/ficha.md);
- no haya pasado el vencimiento. El mismo día todavía se envía.

## Errores y casos frontera

| Qué pasa | Qué ve la persona | Qué hace el sistema |
|---|---|---|
| WhatsApp no está disponible | El negocio sigue viendo Programado | Cuenta un intento y reintenta unos minutos después |
| Falla también el reintento | "No llegó. Llámale por teléfono" | Lo deja como fallido y no lo intenta más |
| WhatsApp avisa después que el mensaje no llegó | Vuelve a Programado, o "No llegó" si ya hubo dos intentos | Reintenta una vez |
| El envío se cae después de pedir el mensaje y antes de anotar el resultado | "No llegó. Llámale por teléfono" | En cada revisión pasa a fallido lo que lleva más de cinco minutos en Enviando. No reintenta, porque el mensaje pudo salir |
| WhatsApp confirma después un mensaje que figuraba como "No llegó" | Enviado | Lo pasa a enviado. Para reconocer un aviso de entrega necesita tener el identificador del mensaje |
| Se pidió el envío y WhatsApp no respondió | "No llegó. Llámale por teléfono" | No reintenta, porque el mensaje pudo salir y llegaría dos veces |
| El teléfono no tiene WhatsApp | "No llegó" después del reintento | Lo trata como cualquier otro fallo |
| El mensaje no llega y el cliente ya pidió la baja o tiene un pago registrado | "No llegó" | Lo deja como fallido y no reintenta |
| El envío estuvo detenido en la fecha del aviso | El cliente recibe el mensaje más tarde | Al volver manda lo pendiente. Si ya pasó el vencimiento, lo deja como fallido |
| Dos copias del envío corren a la vez | El cliente recibe un solo mensaje | Solo una consigue pasarlo de programado a enviando |
| Se marca el pago mientras el mensaje está saliendo | Enviando y después Enviado | El mensaje ya no se puede detener, pero no se reintenta |
| El mismo aviso de WhatsApp llega dos veces | Nada cambia la segunda vez | Lo reconoce y lo ignora |

## Permisos

- Puede: el proceso de envío manda lo programado. WhatsApp informa la entrega con una firma válida. El negocio ve el resultado de lo suyo.
- No puede: el negocio no fuerza un envío ni un reintento. Nadie sin firma cambia un estado.

## Datos

| Entidad | Qué hace con ella |
|---|---|
| Negocio | Lee el nombre para el mensaje y la zona horaria |
| Cliente | Lee nombre, teléfono y si acepta mensajes |
| Recordatorio | Busca lo programado y lee el pago registrado. Cambia estado, `enviando_desde`, intentos y `mensaje_id` |

Los estados están en el [modelo de datos](../../modelo-de-datos.md#relaciones).

## Contratos

Envío: el recordatorio se guarda como `enviando`, con la hora en `enviando_desde`, antes de pedir nada. Después, el módulo de WhatsApp pide a la API oficial un mensaje y guarda el identificador que devuelve, para reconocer los avisos de entrega. Si la respuesta llega cuando ya figuraba como fallido y acepta el mensaje, lo guarda y lo pasa a `enviado`.

Entrega: `POST /api/whatsapp/avisos`, con el formato de la API oficial.

- Entrada: identificador del mensaje y si llegó o falló. Si llegó y el recordatorio está fallido, pasa a `enviado`.
- Salida: 200, también si el aviso está repetido o el mensaje no se conoce.
- Error: 401 si la firma no es válida.

## Llamadas

### Desde las pantallas

| Pantalla | Momento | Llamadas | Cuáles | Detalle |
|---|---|---|---|---|
| inicio.html | al abrir | 1 | `GET /api/recordatorios` | La misma de ver el estado: se pide una sola vez |
| inicio.html | al actuar | 0 | — | Aquí el negocio solo mira |
| inicio.html | sin tocar nada | 0 | — | El estado nuevo se ve al recargar |
| aviso.html | al abrir | 0 | — | Es un mensaje de WhatsApp: no llama al servidor |
| aviso.html | al actuar | 0 | — | — |
| aviso.html | sin tocar nada | 0 | — | — |

### A otros servicios

| Servicio | Cuándo | Cómo se agrupa | Máximo a la vez | Reintentos | Tiempo límite |
|---|---|---|---|---|---|
| WhatsApp | En cada revisión, por lo que ya toca enviar | No agrupa: su API recibe un mensaje por petición. Sale en segundo plano, en el proceso de envío | 5 | 1 | 10 segundos |

## Listas

No aplica: el envío no muestra ninguna lista.

## Vencimientos

| Qué vence | Cuándo | Qué pasa |
|---|---|---|
| Un recordatorio en Enviando | A los cinco minutos | Pasa a fallido y no se reintenta |
| Un recordatorio sin enviar | Al terminar el día de su vencimiento | Pasa a fallido y el negocio lo ve |

## Seguridad propia

| Abuso | Control |
|---|---|
| Un aviso falso marca mensajes como fallidos para provocar reenvíos | Se comprueba la firma antes de leer nada |
| Muchos recordatorios al mismo cliente para acosarlo | La baja del cliente corta todo y se vigila cuántos la piden |
| Los teléfonos acaban en los registros | Se registra el identificador, el resultado y la hora, sin nombre ni teléfono |

## Diagramas

```mermaid
flowchart TD
  toca["Programado que ya toca"] --> vencido{"¿Ya pasó el vencimiento?"}
  vencido -- "sí" --> fallido["Fallido: el negocio lo ve"]
  vencido -- "no" --> vale{"¿Acepta y sin pago registrado?"}
  vale -- "no" --> cancelado["Cancelado"]
  vale -- "sí" --> enviando["Enviando"]
  enviando --> resultado{"¿Qué pasa con la petición?"}
  resultado -- "aceptada" --> enviado["Enviado"]
  resultado -- "sin respuesta o pasa el plazo" --> fallido
  fallido -- "WhatsApp confirma después" --> enviado
  resultado -- "no sale o la rechazan" --> queda{"¿Queda reintento, acepta y sin pago?"}
  enviado -- "avisan que no llegó" --> queda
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
  Envio->>Base: en cada revisión, lo que lleva más de cinco minutos enviando pasa a fallido
  Envio->>Base: comprueba y pasa uno a enviando
  Envio->>Canal: pide el mensaje
  alt responde que lo acepta, aunque sea tarde
    Canal-->>Envio: identificador del mensaje
    Envio->>Base: enviado
  else no está disponible o lo rechaza
    Envio->>Base: programado o fallido
  else no responde
    Envio->>Base: fallido sin reintento
  end
  Canal->>Web: aviso firmado de entrega
  alt no llegó
    Web->>Base: programado o fallido
  else llegó y figuraba como fallido
    Web->>Base: enviado
  end
```
