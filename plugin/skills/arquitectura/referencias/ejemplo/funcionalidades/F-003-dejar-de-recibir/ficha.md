---
id: F-003
estado: aprobado
cubre: US-003, FR-005, FR-006
pantallas: aviso.html, inicio.html
adr: ADR-001, ADR-002
entidades: Cliente, Recordatorio
---

# F-003 — Dejar de recibir mensajes

## Qué hace

El cliente responde BAJA y no vuelve a recibir recordatorios. El negocio lo ve marcado y no puede programarle más.

## Camino normal

1. El cliente responde BAJA al recordatorio.
2. Recibe una confirmación: "Listo. No recibirás más recordatorios".
3. Sus recordatorios programados pasan a Cancelado.
4. El negocio lo ve como "No acepta mensajes".

## Errores y casos frontera

| Qué pasa | Qué ve la persona | Qué hace el sistema |
|---|---|---|
| Escribe "baja" en minúsculas o con espacios alrededor | La confirmación | La acepta |
| Responde otra cosa o no responde | Nada | No cambia nada y no guarda el texto |
| Responde BAJA dos veces | Una sola confirmación | La segunda no cambia nada |
| Ese teléfono es cliente de varios negocios | La confirmación | La baja vale para todos, porque todos usan el mismo número de WhatsApp |
| El teléfono no es de ningún cliente | Nada | No guarda nada |
| La confirmación no se puede enviar | No llega la confirmación | La baja queda hecha igual |
| La web está caída cuando llega la respuesta | La confirmación llega más tarde | WhatsApp repite el aviso hasta que se recibe |
| Responde mientras un recordatorio está saliendo | Recibe ese mensaje y ninguno más | Termina ese envío y cancela el resto |
| El negocio intenta programarle después | "Este cliente no acepta mensajes" | No guarda nada |
| El cliente quiere volver a recibirlos | No hay forma desde la web | Solo cambia si el negocio borra al cliente, lo registra de nuevo y confirma que aceptó |
| El cliente pide que borren sus datos | El negocio registra la solicitud y el cliente sale de la lista | Borra al cliente y sus recordatorios |

## Permisos

- Puede: el cliente pide la baja desde su teléfono. WhatsApp la entrega con una firma válida.
- No puede: el negocio no puede volver a activar la aceptación. Nadie sin firma da de baja a nadie.

## Datos

| Entidad | Qué hace con ella |
|---|---|
| Cliente | Busca por teléfono y pone que no acepta mensajes |
| Recordatorio | Cancela los programados de ese cliente |

## Contratos

Respuesta del cliente: `POST /api/whatsapp/avisos`, con el formato de la API oficial.

- Entrada: teléfono de quien escribe y texto del mensaje.
- Salida: 200, también si el texto no es BAJA o el teléfono no se conoce.
- Error: 401 si la firma no es válida. 500 si no se puede guardar, para que WhatsApp lo repita.

La confirmación sale por el mismo módulo de WhatsApp que los recordatorios.

## Seguridad propia

| Abuso | Control |
|---|---|
| Alguien finge la respuesta de otro para cortarle los avisos | Solo se aceptan avisos firmados por WhatsApp |
| El negocio reactiva a quien se dio de baja | La web no ofrece esa acción y el servidor no la admite |
| Las respuestas del cliente guardan datos de más | El texto no se guarda |

## Diagramas

```mermaid
flowchart TD
  llega["Llega una respuesta"] --> firma{"¿Firma válida?"}
  firma -- "no" --> rechazo["Rechaza con 401"]
  firma -- "sí" --> texto{"¿Dice BAJA?"}
  texto -- "no" --> nada["No cambia nada"]
  texto -- "sí" --> quien{"¿Cliente que aún acepta?"}
  quien -- "no" --> nada
  quien -- "sí" --> baja["Marca que no acepta"]
  baja --> cancelar["Cancela sus programados"]
  cancelar --> confirmar["Envía la confirmación"]
```

```mermaid
sequenceDiagram
  actor Cliente
  participant Canal as WhatsApp
  participant Web as Proceso web
  participant Base as PostgreSQL
  Cliente->>Canal: BAJA
  Canal->>Web: aviso firmado
  Web->>Base: marca que no acepta y cancela lo programado
  alt se guarda
    Base-->>Web: hecho
    Web-->>Canal: 200
    Web->>Canal: confirmación
    Canal-->>Cliente: ya no recibirás más
  else no se puede guardar
    Web-->>Canal: 500
    Canal->>Web: repite el aviso más tarde
  end
```
