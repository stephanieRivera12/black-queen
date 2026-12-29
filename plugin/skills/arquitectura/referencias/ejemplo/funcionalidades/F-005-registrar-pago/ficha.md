---
id: F-005
estado: aprobado
cubre: US-005, FR-008
pantallas: inicio.html
adr: ADR-002
entidades: Cliente, Recordatorio
---

# F-005 — Registrar que un cliente pagó

## Qué hace

El negocio marca un recordatorio como pagado. Los avisos que faltaban a ese cliente ya no salen.

## Camino normal

1. El negocio busca el recordatorio en la lista.
2. Pulsa "Marcar como pagado".
3. Ese recordatorio queda como pagado.
4. Todos los programados de ese cliente pasan a Cancelado, aunque sean de otra deuda.
5. Los que ya salieron o están saliendo no se vuelven a enviar.
6. Ve cuántos se cancelaron.

## Errores y casos frontera

| Qué pasa | Qué ve la persona | Qué hace el sistema |
|---|---|---|
| El cliente no tiene otros programados | "Pago registrado" | Solo marca el pago |
| Pulsa dos veces | El mismo resultado | La segunda no cambia nada |
| Dos personas con la misma cuenta lo marcan a la vez | Las dos lo ven pagado | El pago se registra una sola vez |
| Un aviso de ese cliente está saliendo en ese momento | Ese aparece Enviando y después Enviado | Termina ese envío, no lo reintenta y cancela los programados |
| Un aviso ya enviado resulta que no llegó | "No llegó" | No lo reintenta: tiene el pago registrado |
| Se corta la conexión | "No pudimos registrar el pago. Inténtalo otra vez" | Se marca y se cancela todo junto, o nada |
| El recordatorio ya no existe porque se borró el cliente | "Ese recordatorio ya no existe" | No cambia nada |
| La sesión terminó | La pantalla de inicio de sesión | No cambia nada |
| Se marcó por error | No hay forma de deshacerlo | El negocio programa los avisos de nuevo, aunque repita los datos de los cancelados |
| El cliente pagó solo una parte | No hay dónde anotarlo | Solo existe pagado o no pagado |

## Permisos

- Puede: el negocio con su sesión, sobre sus clientes.
- No puede: el cliente, nadie sin sesión, ni otro negocio.

## Datos

| Entidad | Qué hace con ella |
|---|---|
| Cliente | Lee de quién es el recordatorio |
| Recordatorio | Marca pagado el elegido, con el día en `pagado_el`. Anota el pago registrado en los del cliente que ya existen. Cancela los programados |

Ese día también sirve para medir, como dice el [RFC](../../rfc.md#medición). Pulsar otra vez no lo cambia.

## Contratos

`POST /api/recordatorios/{id}/pago` sigue las [convenciones](../../contratos.md).

- Entrada: el `{id}` del recordatorio en la ruta, sin cuerpo.
- Salida: 200 con `cancelados`, el número de avisos anulados. Repetida, responde 200 con cero.

| Error | Código | Cuándo |
|---|---|---|
| 401 | `sin_sesion` | No hay sesión |
| 404 | `recordatorio_no_encontrado` | No existe o es de otro negocio |

## Llamadas

### Desde las pantallas

| Pantalla | Momento | Llamadas | Cuáles | Detalle |
|---|---|---|---|---|
| inicio.html | al abrir | 1 | `GET /api/recordatorios` | La misma de ver el estado: se pide una sola vez |
| inicio.html | al actuar: marcar como pagado | 1 | `POST /api/recordatorios/{id}/pago` | Con la respuesta, la pantalla cambia las filas de ese cliente sin volver a pedir la lista |
| inicio.html | sin tocar nada | 0 | — | — |

### A otros servicios

No aplica: registrar un pago solo usa la base de datos.

## Listas

No aplica: solo cambia filas de la lista, que es de la ficha de ver el estado.

## Vencimientos

| Qué vence | Cuándo | Qué pasa |
|---|---|---|
| El día del pago | Al borrar a su cliente | Se borra con el recordatorio y deja de contar en lo que se mide |

## Seguridad propia

| Abuso | Control |
|---|---|
| Cancelar los avisos de otro negocio probando identificadores | Se busca dentro del negocio de la sesión y se responde 404 |
| Otra web hace marcar el pago con la sesión abierta | El servidor comprueba que la petición viene de la propia web, según [seguridad](../../seguridad.md#controles) |

## Diagramas

```mermaid
flowchart TD
  marcar["Marcar como pagado"] --> sesion{"¿Hay sesión?"}
  sesion -- "no" --> entrar["Pide iniciar sesión"]
  sesion -- "sí" --> existe{"¿Es de este negocio?"}
  existe -- "no" --> falta["Avisa que no existe"]
  existe -- "sí" --> guardar{"¿Se puede guardar?"}
  guardar -- "no" --> error["Avisa y no cambia nada"]
  guardar -- "sí" --> pagado["Marca pagado"]
  pagado --> anotar["Anota el pago registrado en los del cliente"]
  anotar --> cancelar["Cancela los programados"]
  cancelar --> contar["Dice cuántos canceló"]
```
