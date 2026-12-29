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

El cliente responde BAJA y no vuelve a recibir recordatorios. Si además pide que borren sus datos, el negocio los borra.

## Camino normal

Para dejar de recibir mensajes:

1. El cliente responde BAJA al recordatorio.
2. Recibe una confirmación: "Listo. No recibirás más recordatorios".
3. Sus recordatorios programados pasan a Cancelado.
4. El negocio lo ve como "No acepta mensajes".

Para borrar sus datos:

1. El cliente se lo pide al negocio.
2. El negocio pulsa "Borrar datos del cliente" en uno de sus recordatorios.
3. Lee que se borran el cliente y sus recordatorios, y que no se puede deshacer. Confirma.
4. Ve "Datos borrados" y el cliente ya no aparece.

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
| Responde mientras un recordatorio está saliendo | Recibe ese mensaje y ninguno más | Termina ese envío, cancela los programados y no lo reintenta |
| El negocio intenta programarle después | "Este cliente no acepta mensajes" | No guarda nada |
| El cliente quiere volver a recibirlos | No hay forma desde la web | Solo cambia si el negocio borra al cliente, lo registra de nuevo y confirma que aceptó |
| Otro negocio registra ese teléfono después de la baja | El negocio tiene que confirmar que la persona aceptó | La baja anterior no pasa al cliente nuevo |
| Se borra a un cliente con un mensaje saliendo | El cliente puede recibir ese último mensaje | Borra todo y descarta el resultado del envío |
| El negocio abre la confirmación y cancela | La lista sigue igual | No borra nada |
| Borra dos veces o desde dos equipos | "Ese cliente ya no existe" | La segunda no cambia nada |
| Se corta la conexión al borrar | "No pudimos borrar. Inténtalo otra vez" | Borra todo junto o nada |

## Permisos

- Puede: el cliente pide la baja desde su teléfono y WhatsApp la entrega con una firma válida. El negocio con su sesión borra a sus clientes.
- No puede: el negocio no puede volver a activar la aceptación. Nadie sin firma da de baja a nadie. Nadie borra clientes de otro negocio.

## Datos

| Entidad | Qué hace con ella |
|---|---|
| Cliente | Con la baja, pone que no acepta mensajes. Con el borrado, lo elimina |
| Recordatorio | Con la baja, cancela los programados. Con el borrado, elimina todos los del cliente |

## Contratos

Respuesta del cliente: `POST /api/whatsapp/avisos`, con el formato de la API oficial.

- Entrada: teléfono de quien escribe y texto del mensaje.
- Salida: 200, también si el texto no es BAJA o el teléfono no se conoce.
- Error: 401 si la firma no es válida. 500 si no se puede guardar, para que WhatsApp lo repita.

La confirmación sale por el mismo módulo de WhatsApp que los recordatorios.

Borrado: `DELETE /api/clientes/{id}` sigue las [convenciones](../../contratos.md).

- Entrada: el `{id}` del cliente en la ruta, sin cuerpo.
- Salida: 204 sin contenido.
- Errores: 401 `sin_sesion` si no hay sesión. 404 `cliente_no_encontrado` si no existe, ya se borró o es de otro negocio.

## Llamadas

### Desde las pantallas

| Pantalla | Momento | Llamadas | Cuáles | Detalle |
|---|---|---|---|---|
| inicio.html | al abrir | 1 | `GET /api/recordatorios` | La misma de ver el estado: se pide una sola vez |
| inicio.html | al actuar: borrar los datos del cliente | 1 | `DELETE /api/clientes/{id}` | La pantalla quita sus recordatorios sin volver a pedir la lista |
| inicio.html | sin tocar nada | 0 | — | — |
| aviso.html | al abrir | 0 | — | Es un mensaje de WhatsApp: no llama al servidor |
| aviso.html | al actuar: responder BAJA | 0 | — | La respuesta la entrega WhatsApp, no la pantalla |
| aviso.html | sin tocar nada | 0 | — | — |

### A otros servicios

| Servicio | Cuándo | Cómo se agrupa | Máximo a la vez | Reintentos | Tiempo límite |
|---|---|---|---|---|---|
| WhatsApp | Al recibir una baja | No agrupa: es una sola confirmación por baja | 5 | 0 | 10 segundos |

## Listas

No aplica: solo quita filas de la lista, que es de la ficha de ver el estado.

## Vencimientos

No aplica: la baja y el borrado se hacen en el momento. Las copias de seguridad caducan según el [RFC](../../rfc.md#infraestructura-y-despliegue).

## Seguridad propia

| Abuso | Control |
|---|---|
| Alguien finge la respuesta de otro para cortarle los avisos | Solo se aceptan avisos firmados por WhatsApp |
| El negocio reactiva a quien se dio de baja | La web no ofrece esa acción y el servidor no la admite |
| Las respuestas del cliente guardan datos de más | El texto no se guarda |
| Borrar clientes de otro negocio probando identificadores | Se busca dentro del negocio de la sesión y se responde 404 |
| Otra web hace borrar con la sesión abierta | El servidor comprueba que la petición viene de la propia web, según [seguridad](../../seguridad.md#controles) |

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
flowchart TD
  pide["El negocio pulsa Borrar datos"] --> confirma{"¿Confirma?"}
  confirma -- "no" --> igual["No cambia nada"]
  confirma -- "sí" --> sesion{"¿Hay sesión?"}
  sesion -- "no" --> entrar["Pide iniciar sesión"]
  sesion -- "sí" --> existe{"¿Es su cliente y existe?"}
  existe -- "no" --> falta["Avisa que ya no existe"]
  existe -- "sí" --> borrar{"¿Se puede borrar todo junto?"}
  borrar -- "no" --> error["Avisa y no cambia nada"]
  borrar -- "sí" --> hecho["Borra cliente y recordatorios"]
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
