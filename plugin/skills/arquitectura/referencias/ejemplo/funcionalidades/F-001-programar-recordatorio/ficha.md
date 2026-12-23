---
id: F-001
estado: aprobado
cubre: US-001, FR-001, FR-002, FR-006
pantallas: inicio.html
adr: ADR-001, ADR-002
entidades: Negocio, Cliente, Recordatorio
---

# F-001 — Programar un recordatorio

## Qué hace

El negocio dice a quién avisar, cuánto debe, cuándo vence y qué día sale el aviso. El recordatorio queda guardado y visible en la lista.

## Camino normal

1. El negocio entra a la pantalla de recordatorios.
2. Elige un cliente. Si es nuevo, escribe su nombre y teléfono y marca que esa persona aceptó recibir mensajes.
3. Escribe el monto, la fecha de vencimiento y la fecha del aviso.
4. Pulsa "Programar recordatorio".
5. Ve "Recordatorio guardado para Marta Gil" y el recordatorio aparece en la lista como Programado.

## Errores y casos frontera

| Qué pasa | Qué ve la persona | Qué hace el sistema |
|---|---|---|
| Falta un dato, el monto no es mayor que cero o el teléfono no es válido | El campo marcado y qué se espera. Lo escrito se conserva | No guarda nada |
| La fecha del aviso es hoy o ya pasó | "Esa fecha ya pasó. Elige una fecha futura" | No guarda nada |
| El vencimiento es anterior a la fecha del aviso | "El aviso tiene que salir antes del vencimiento o ese mismo día" | No guarda nada |
| El cliente pidió no recibir mensajes | "Este cliente no acepta mensajes" | No guarda nada |
| Cliente nuevo sin marcar que aceptó | "Confirma que esta persona aceptó recibir mensajes" | No guarda ni el cliente ni el recordatorio |
| Cliente nuevo con un teléfono que el negocio ya tiene | "Ese teléfono ya es de Marta Gil" y puede elegirla | No crea un segundo cliente |
| La sesión terminó | La pantalla de inicio de sesión | No guarda nada |
| Se corta la conexión al guardar | "No pudimos guardar. Revisa tu conexión e inténtalo otra vez". Lo escrito se conserva | Si el primer intento sí llegó, el segundo no lo duplica |
| Pulsa dos veces "Programar recordatorio" | Un solo recordatorio en la lista | Devuelve el que ya existe |
| Dos personas con la misma cuenta programan el mismo recordatorio a la vez | Las dos ven un solo recordatorio | La base admite uno y la segunda petición recibe ese mismo |
| El cliente pide la baja mientras se escribe el formulario | "Este cliente no acepta mensajes" | Comprueba la aceptación en el momento de guardar |

## Permisos

- Puede: el negocio con su sesión iniciada, y solo para sus clientes.
- No puede: nadie sin sesión, ni otro negocio. El cliente que debe no entra a la web.

## Datos

| Entidad | Qué hace con ella |
|---|---|
| Negocio | Lee la zona horaria para saber qué día es hoy |
| Cliente | Lee si acepta mensajes. Crea el cliente nuevo |
| Recordatorio | Crea uno en estado programado, con cero intentos |

## Contratos

`POST /api/recordatorios` sigue las [convenciones](../../contratos.md).

- Entrada: `cliente_id`, o `cliente` con `nombre`, `telefono` y `acepta_mensajes`. Además `monto`, `vence_el` y `enviar_el`.
- Salida: 201 con el recordatorio. Si ya existía uno igual, 200 con ese.

| Error | Código | Cuándo |
|---|---|---|
| 400 | `dato_invalido` | Falta un dato o no tiene el formato |
| 400 | `fecha_pasada` | `enviar_el` no es futura |
| 400 | `vencimiento_anterior` | `vence_el` es anterior a `enviar_el` |
| 400 | `falta_aceptacion` | Cliente nuevo sin `acepta_mensajes` |
| 401 | `sin_sesion` | No hay sesión |
| 404 | `cliente_no_encontrado` | El cliente no existe o es de otro negocio |
| 409 | `cliente_no_acepta` | El cliente pidió la baja |
| 409 | `telefono_repetido` | El negocio ya tiene ese teléfono. Devuelve el `cliente_id` |

## Seguridad propia

| Abuso | Control |
|---|---|
| Programar sobre el cliente de otro negocio cambiando el `cliente_id` | El servidor busca el cliente dentro del negocio de la sesión |
| Mandar mensajes a quien no los pidió | Sin la confirmación no se crea el cliente. La baja no se puede deshacer desde la web |
| Meter código en el nombre del cliente | El nombre se muestra como texto y tiene un largo máximo |

## Diagramas

```mermaid
flowchart TD
  inicio["El negocio pulsa Programar"] --> sesion{"¿Hay sesión?"}
  sesion -- "no" --> entrar["Pide iniciar sesión"]
  sesion -- "sí" --> datos{"¿Datos y fechas válidos?"}
  datos -- "no" --> corregir["Marca el campo y explica"]
  datos -- "sí" --> cliente{"¿Cliente nuevo?"}
  cliente -- "sí" --> nuevo{"¿Confirmó y el teléfono es nuevo?"}
  nuevo -- "no" --> corregir
  cliente -- "no" --> acepta{"¿Acepta mensajes?"}
  acepta -- "no" --> aviso["Avisa que no acepta mensajes"]
  nuevo -- "sí" --> repetido{"¿Ya existe uno igual?"}
  acepta -- "sí" --> repetido
  repetido -- "sí" --> visible["Muestra el que ya existe"]
  repetido -- "no" --> guardar["Guarda como programado"]
  guardar --> visible
```
