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
2. Elige un cliente. Si no está en la lista, escribe su nombre y teléfono y marca que esa persona aceptó recibir mensajes.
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
| Escribe como nuevo un teléfono que el negocio ya tiene | El recordatorio guardado con el nombre que ya estaba | Usa ese cliente y no crea otro |
| Ese cliente ya registrado pidió la baja | "Este cliente no acepta mensajes" | No guarda nada, aunque se marque que aceptó |
| La sesión terminó | La pantalla de inicio de sesión | No guarda nada |
| Se corta la conexión al guardar | "No pudimos guardar. Revisa tu conexión e inténtalo otra vez". Lo escrito se conserva | Si el primer intento sí llegó, el segundo no lo duplica |
| Pulsa dos veces "Programar recordatorio" | Un solo recordatorio en la lista | Devuelve el que ya existe |
| Repite los datos de un recordatorio cancelado | Un recordatorio nuevo, como Programado | Solo se comparan los programados |
| Dos personas con la misma cuenta programan el mismo recordatorio a la vez | Las dos ven un solo recordatorio | La base admite un solo programado igual y la segunda petición recibe ese mismo |
| El cliente pide la baja mientras se escribe el formulario | "Este cliente no acepta mensajes" | Comprueba la aceptación en el momento de guardar |

## Permisos

- Puede: el negocio con su sesión iniciada, y solo para sus clientes.
- No puede: nadie sin sesión, ni otro negocio. El cliente que debe no entra a la web.

## Datos

| Entidad | Qué hace con ella |
|---|---|
| Negocio | Lee la zona horaria para saber qué día es hoy |
| Cliente | Busca por teléfono y lee si acepta mensajes. Crea el que no existe |
| Recordatorio | Crea uno en estado programado, con cero intentos |

## Contratos

`POST /api/recordatorios` sigue las [convenciones](../../contratos.md).

- Entrada: `cliente_id`, o `cliente` con `nombre`, `telefono` y `acepta_mensajes`. Además `monto`, `vence_el` y `enviar_el`.
- Con `cliente`, si el negocio ya tiene ese `telefono` se usa ese cliente y su nombre no cambia.
- Salida: 201 con el recordatorio. Si ya hay uno programado igual (cliente, `monto`, `vence_el` y `enviar_el`), 200 con ese.

| Error | Código | Cuándo |
|---|---|---|
| 400 | `dato_invalido` | Falta un dato o no tiene el formato |
| 400 | `fecha_pasada` | `enviar_el` no es futura |
| 400 | `vencimiento_anterior` | `vence_el` es anterior a `enviar_el` |
| 400 | `falta_aceptacion` | Cliente nuevo sin `acepta_mensajes` |
| 401 | `sin_sesion` | No hay sesión |
| 404 | `cliente_no_encontrado` | El cliente no existe o es de otro negocio |
| 409 | `cliente_no_acepta` | El cliente pidió la baja |

## Seguridad propia

| Abuso | Control |
|---|---|
| Programar sobre el cliente de otro negocio cambiando el `cliente_id` | El servidor busca el cliente dentro del negocio de la sesión |
| Mandar mensajes a quien no los pidió | Sin la confirmación no se crea el cliente. La baja no se puede deshacer desde la web |
| Otra web hace programar con la sesión abierta | La cookie de sesión no viaja desde otros sitios, según [seguridad](../../seguridad.md) |
| Meter código en el nombre del cliente | El nombre se muestra como texto y tiene un largo máximo |

## Diagramas

```mermaid
flowchart TD
  inicio["El negocio pulsa Programar"] --> sesion{"¿Hay sesión?"}
  sesion -- "no" --> entrar["Pide iniciar sesión"]
  sesion -- "sí" --> datos{"¿Datos y fechas válidos?"}
  datos -- "no" --> corregir["Marca el campo y explica"]
  datos -- "sí" --> cliente{"¿Escribe un cliente nuevo?"}
  cliente -- "sí" --> confirma{"¿Marcó que aceptó?"}
  confirma -- "no" --> corregir
  confirma -- "sí" --> existe{"¿El teléfono ya está?"}
  cliente -- "no" --> acepta{"¿Acepta mensajes?"}
  existe -- "sí" --> acepta
  existe -- "no" --> crear["Crea el cliente"]
  acepta -- "no" --> aviso["Avisa que no acepta mensajes"]
  acepta -- "sí" --> repetido{"¿Hay uno programado igual?"}
  crear --> repetido
  repetido -- "sí" --> visible["Muestra el que ya existe"]
  repetido -- "no" --> guardar["Guarda como programado"]
  guardar --> visible
```
