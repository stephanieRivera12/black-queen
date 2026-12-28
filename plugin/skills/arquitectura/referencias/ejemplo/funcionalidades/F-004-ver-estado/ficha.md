---
id: F-004
estado: aprobado
cubre: US-004, FR-007
pantallas: inicio.html
adr: ADR-002
entidades: Cliente, Recordatorio
---

# F-004 — Ver el estado de los recordatorios

## Qué hace

El negocio ve cada recordatorio con su cliente y lo que pasó con el envío. Así sabe a quién llamar.

## Camino normal

1. El negocio abre la pantalla de recordatorios.
2. Ve la lista, con la fecha de aviso más reciente primero.
3. Cada línea muestra el cliente, el monto, el vencimiento y su estado.

| Estado | Qué significa |
|---|---|
| Programado | Aún no ha salido |
| Enviando | Se está pidiendo el mensaje a WhatsApp |
| Enviado | WhatsApp aceptó el mensaje |
| No llegó | No se entregó o venció sin enviarse. Se muestra "Llamar" |
| Cancelado | Se anuló por un pago o por la baja |

Aparte del estado, se ve si está pagado y si el cliente no acepta mensajes.

## Errores y casos frontera

| Qué pasa | Qué ve la persona | Qué hace el sistema |
|---|---|---|
| Todavía no hay recordatorios | "Todavía no hay recordatorios. Programa el primero" | Devuelve la lista vacía |
| La lista tarda | "Cargando recordatorios" | Espera la respuesta |
| No hay conexión o el servidor no responde | "No pudimos cargar los recordatorios" y un botón para reintentar | No cambia nada |
| Falla al cargar más | Lo que ya veía y un botón para reintentar | Repite solo esa petición |
| Pide más con una marca inventada o de otro negocio | Un aviso de dato inválido o una lista vacía | No revela nada más |
| La sesión terminó | La pantalla de inicio de sesión | No devuelve datos |
| Recarga varias veces | La misma lista al día | Solo lee |
| Un estado cambia con la pantalla abierta | El cambio aparece al recargar | La pantalla no se actualiza sola |
| Hay más recordatorios de los que caben en una respuesta | Los más recientes y "Cargar más", hasta que no quede ninguno | Sigue desde el último visto, sin repetir ni saltar |

## Permisos

- Puede: el negocio con su sesión, y ve solo sus clientes.
- No puede: nadie sin sesión, ni otro negocio.

## Datos

| Entidad | Qué hace con ella |
|---|---|
| Cliente | Lee nombre, teléfono y si acepta mensajes |
| Recordatorio | Lee monto, fechas, estado y si está pagado |

## Contratos

`GET /api/recordatorios` sigue las [convenciones](../../contratos.md).

- Entrada: `despues`, la marca del último recordatorio visto; sin ella, los primeros. `limite`, cuántos trae; los tamaños están en [Listas](../../contratos.md#listas).
- Salida: 200 con los recordatorios, cada uno con los datos de su cliente, y si hay más. La marca para seguir lleva la fecha y el `id` del último, y sirve aunque ese ya se haya borrado.

| Error | Código | Cuándo |
|---|---|---|
| 400 | `dato_invalido` | `despues` no es una marca del servidor o `limite` pasa del máximo |
| 401 | `sin_sesion` | No hay sesión |

## Llamadas

### Desde las pantallas

| Pantalla | Momento | Llamadas | Cuáles | Detalle |
|---|---|---|---|---|
| inicio.html | al abrir | 1 | `GET /api/recordatorios` | Trae cada recordatorio con los datos de su cliente |
| inicio.html | al actuar: cargar más | 1 | `GET /api/recordatorios` | Pide solo los siguientes al último visto |
| inicio.html | al actuar: reintentar | 1 | `GET /api/recordatorios` | Repite solo la que falló |
| inicio.html | sin tocar nada | 0 | — | La pantalla no se actualiza sola |

### A otros servicios

No aplica: solo lee la base de datos.

## Listas

| Lista | Orden | Desempate | Filtros | Forma | Continúa |
|---|---|---|---|---|---|
| L-001 | `enviar_el`, lo más reciente primero | `id` | Ninguno | cargar-mas | último visto |

## Vencimientos

No aplica: la lista solo lee y su marca para seguir no caduca.

## Seguridad propia

| Abuso | Control |
|---|---|
| Ver la lista de otro negocio | El negocio sale de la sesión, nunca de la petición |
| Que los teléfonos queden guardados en un equipo compartido | La respuesta pide no guardarse en caché |

## Diagramas

```mermaid
flowchart TD
  abrir["El negocio abre la lista"] --> sesion{"¿Hay sesión?"}
  sesion -- "no" --> entrar["Pide iniciar sesión"]
  sesion -- "sí" --> pedir["Pide sus recordatorios"]
  pedir --> responde{"¿Responde el servidor?"}
  responde -- "no" --> reintentar["Avisa y ofrece reintentar"]
  reintentar --> pedir
  responde -- "sí" --> hay{"¿Hay recordatorios?"}
  hay -- "no" --> vacia["Invita a programar el primero"]
  hay -- "sí" --> lista["Muestra la lista con estados"]
```
