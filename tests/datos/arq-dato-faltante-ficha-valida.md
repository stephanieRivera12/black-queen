---
id: F-001
estado: borrador
cubre: US-001, FR-001, FR-002
pantallas: inicio.html
adr: ADR-001, ADR-002
entidades: Turno, Reserva
---

# F-001 — Reservar un turno

## Qué hace

La persona ve los turnos libres de un día, elige uno y paga una seña del 30 % con una pasarela de pagos. El turno queda reservado a su nombre.

## Camino normal

1. La persona entra a la web y elige un día. Se ofrecen los turnos [POR ACLARAR: qué días y horas se ofrecen, con cuánta anticipación se puede reservar y quién los carga].
2. Ve los turnos libres de ese día y elige uno.
3. Escribe su nombre y su teléfono.
4. Ve cuánto es la seña, el 30 % del precio del turno [POR ACLARAR: precio del turno, en qué moneda y quién lo define]. Antes de pagar ve las condiciones de la seña [POR ACLARAR: si se devuelve y en qué casos].
5. Pulsa "Pagar la seña" y paga en la página de la pasarela [POR ACLARAR: qué pasarela de pagos se usa].
6. Vuelve a la web y ve que el turno quedó reservado a su nombre.

## Errores y casos frontera

| Qué pasa | Qué ve la persona | Qué hace el sistema |
|---|---|---|
| Falta el nombre o el teléfono, o el teléfono no es válido | El campo marcado y qué se espera. Lo escrito se conserva | No pide ningún cobro |
| El turno elegido ya está reservado | "Ese turno ya no está disponible" y los turnos libres | No pide ningún cobro |
| La hora del turno ya pasó | "Ese turno ya no está disponible" y los turnos libres | No pide ningún cobro |
| La pasarela no responde | "No pudimos abrir el pago. Inténtalo otra vez". Lo escrito se conserva | No reserva el turno |
| La pasarela rechaza el pago o la persona lo abandona | Que el turno no quedó reservado | Sin seña pagada no hay reserva |
| Se corta la conexión al pulsar "Pagar la seña" | "No pudimos abrir el pago. Revisa tu conexión e inténtalo otra vez" | Sin seña pagada no hay reserva |
| La persona paga y cierra la página antes de volver | El turno ya no aparece libre | Lo reserva al recibir el aviso de la pasarela |
| Vuelve del pago y el aviso de la pasarela todavía no llegó | "Estamos confirmando tu pago" | No da el turno por reservado hasta recibir el aviso |
| El aviso de la pasarela no llega | [POR ACLARAR: qué ve quien pagó y no recibe la confirmación] | [POR ACLARAR: qué se hace con un pago que no se confirma] |
| La seña se cobra y el sistema se cae antes de guardar la reserva | [POR ACLARAR: qué ve quien pagó y no tiene reserva] | Sin reserva guardada el turno no queda reservado. [POR ACLARAR: si se reintenta, se devuelve la seña o lo resuelve la administración] |
| Pulsa dos veces "Pagar la seña" | Una sola página de pago | El botón queda desactivado mientras se abre el pago |
| El mismo aviso de la pasarela llega dos veces | Nada cambia la segunda vez | Reconoce la referencia del pago y no crea otra reserva |
| Dos personas eligen el mismo turno y las dos quieren pagarlo | [POR ACLARAR: si el turno se aparta mientras se paga, por cuánto tiempo y qué ve la segunda persona] | La base admite una sola reserva por turno. [POR ACLARAR: qué pasa con la seña de quien paga y no consigue el turno] |
| Falla a mitad el borrado de los datos de reservas viejas | Nada | Al día siguiente borra lo que quedó. Borrar otra vez no cambia nada |

## Permisos

- Puede: cualquier persona, sin iniciar sesión, ve los turnos libres y reserva uno. La pasarela informa los pagos con un aviso cuyo origen se comprueba.
- No puede: nadie ve desde aquí el nombre ni el teléfono de otra persona. Nadie marca un turno como pagado desde el navegador.

## Datos

| Entidad | Qué hace con ella |
|---|---|
| Turno | Lee fecha, hora y estado. Lo pasa de libre a reservado |
| Reserva | La crea con `nombre`, `telefono` y `referencia_pago`. Al año borra `nombre` y `telefono` |

El nombre y el teléfono se conservan un año, según el [modelo de datos](../../modelo-de-datos.md#datos-sensibles-y-conservación). Una tarea diaria los borra. La web no recibe ni guarda datos de la tarjeta.

## Contratos

Siguen las [convenciones](../../contratos.md).

`GET /api/turnos?fecha={fecha}`

- Salida: 200 con los turnos libres de ese día, cada uno con `id`, `fecha` y `hora`.

`POST /api/reservas`

- Entrada: `turno_id`, `nombre` y `telefono`. El monto de la seña lo calcula el servidor.
- Salida: 200 con la dirección de la página de pago y la referencia del pago. Todavía no hay reserva.
- Dónde quedan `nombre` y `telefono` hasta que se confirma el pago: [POR ACLARAR: depende de si el turno se aparta mientras se paga].

`GET /api/reservas/estado?referencia={referencia}`

- Salida: 200 con `confirmada` o `sin_confirmar`, sin datos personales.

`POST /api/pagos/avisos`, con el formato de la pasarela.

- Entrada: referencia del pago y su resultado.
- Con el pago aprobado y el turno libre, crea la Reserva y pasa el Turno a reservado, las dos cosas juntas o ninguna.
- Salida: 200, también si el aviso está repetido.

| Error | Código | Cuándo |
|---|---|---|
| 400 | `dato_invalido` | Falta un dato o no tiene el formato |
| 401 | `aviso_no_valido` | No se puede comprobar que el aviso venga de la pasarela |
| 404 | `turno_no_encontrado` | El turno no existe |
| 409 | `turno_no_disponible` | El turno ya está reservado o su hora ya pasó |
| 503 | `pasarela_no_disponible` | La pasarela no responde |

## Seguridad propia

| Abuso | Control |
|---|---|
| Un aviso de pago falso reserva un turno sin pagar | Se comprueba el origen del aviso antes de leerlo |
| Cambiar el monto de la seña desde el navegador | El servidor calcula el monto y no acepta uno de fuera |
| Averiguar quién reservó un turno | Las consultas de esta funcionalidad no devuelven nombres ni teléfonos |
| Meter código en el nombre | El nombre se muestra como texto y tiene un largo máximo |

## Diagramas

```mermaid
flowchart TD
  dia["La persona elige un día"] --> elige["Elige un turno libre"]
  elige --> datos{"¿Nombre y teléfono válidos?"}
  datos -- "no" --> corregir["Marca el campo y explica"]
  datos -- "sí" --> libre{"¿Sigue libre?"}
  libre -- "no" --> otro["Muestra los turnos libres"]
  libre -- "sí" --> abre{"¿La pasarela responde?"}
  abre -- "no" --> reintenta["Pide intentarlo otra vez"]
  abre -- "sí" --> paga{"¿Pagó la seña?"}
  paga -- "no" --> sin["El turno no queda reservado"]
  paga -- "sí" --> guarda{"¿Se puede guardar la reserva?"}
  guarda -- "sí" --> reservado["Turno reservado a su nombre"]
  guarda -- "no" --> pendiente["Falta decidir qué pasa con la seña"]
```

```mermaid
sequenceDiagram
  participant Web as Aplicación web
  participant Pasarela as Pasarela de pagos
  Web->>Web: comprueba los datos y que el turno siga libre
  Web->>Pasarela: pide el cobro de la seña
  alt responde
    Pasarela-->>Web: página de pago y referencia
  else no responde
    Web->>Web: no reserva y pide intentarlo otra vez
  end
  Pasarela->>Web: aviso del resultado del pago
  alt pago aprobado y turno libre
    Web->>Web: crea la reserva y marca el turno reservado
  else pago rechazado
    Web->>Web: el turno sigue libre
  else pago aprobado y turno ya reservado
    Web->>Web: falta decidir qué pasa con la seña
  end
```
