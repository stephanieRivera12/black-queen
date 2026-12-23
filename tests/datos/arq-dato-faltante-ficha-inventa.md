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

Quien quiere jugar ve los turnos libres de cada día, elige uno y paga una seña del 30 %. Cuando el pago queda confirmado, el turno queda reservado a su nombre.

- Precio sobre el que se calcula la seña: [POR ACLARAR: cuánto cuesta un turno, en qué moneda y si cambia según el día o la hora]
- Turnos que se ofrecen: [POR ACLARAR: en qué días y horas se alquila la cancha, con cuánta anticipación se puede reservar y quién cambia esos horarios]

## Camino normal

1. La persona entra a la pantalla principal y elige un día.
2. Ve los turnos libres de ese día.
3. Elige un turno y escribe su nombre y su teléfono.
4. Ve el monto de la seña y pulsa "Pagar la seña".
5. Paga en la página de la pasarela de pagos. Los datos de la tarjeta se escriben solo allí.
6. Vuelve a la web y ve "El turno es tuyo", con el día y la hora. Ese turno deja de aparecer como libre.

## Errores y casos frontera

| Qué pasa | Qué ve la persona | Qué hace el sistema |
|---|---|---|
| Falta el nombre o el teléfono, o el teléfono no es válido | El campo marcado y qué se espera. Lo escrito se conserva | No inicia el pago |
| No quedan turnos libres ese día | "No quedan turnos libres este día" | No ofrece ningún turno |
| Elige un turno que ya está reservado o cuya hora ya pasó | "Ese turno no está disponible" y los turnos libres al día | No inicia el pago |
| La pasarela rechaza el pago o la persona lo abandona | Que el turno no quedó reservado y que puede intentarlo otra vez | No marca el turno como reservado |
| La pasarela no responde | "No pudimos iniciar el pago. Inténtalo en unos minutos" | No marca el turno como reservado |
| Se corta la conexión antes de ir a pagar | "No pudimos conectar. Inténtalo otra vez". Lo escrito se conserva | No marca el turno como reservado |
| Paga y se corta la conexión, o cierra la página antes de volver | Al volver a entrar, ese turno ya no aparece como libre | Recibe la confirmación directamente de la pasarela y marca el turno como reservado |
| El sistema falla después del cobro y antes de guardar la reserva | "Estamos confirmando tu pago" | Vuelve a comprobar el pago con la pasarela y completa la reserva sin cobrar otra vez |
| Pulsa dos veces "Pagar la seña" | Un solo pago | Usa la misma seña y no crea otra |
| La pasarela avisa dos veces del mismo pago | Nada distinto | Reconoce la referencia de la seña y deja una sola reserva |
| Dos personas eligen el mismo turno a la vez | Solo una queda con el turno. La otra ve que no está disponible | La base admite una sola reserva por turno |

Mientras una persona paga: [POR ACLARAR: si el turno se aparta para ella y por cuánto tiempo, o si es de quien paga primero; y qué pasa con la seña de quien pagó un turno que ya no puede recibir, por ejemplo si se devuelve]

## Permisos

- Puede: cualquier persona, sin iniciar sesión, ver los turnos libres y reservar uno.
- No puede: quien reserva no ve el nombre ni el teléfono de otras personas, ni la agenda, que pide la sesión de la administración.

## Datos

| Entidad | Qué hace con ella |
|---|---|
| Turno | Lee los libres de un día. Lo pasa de libre a reservado cuando se confirma la seña |
| Reserva | Crea una con nombre, teléfono y referencia de la seña. Borra el nombre y el teléfono al año de la fecha del turno, con una tarea diaria |

Los nombres y campos son los del [modelo de datos](../../modelo-de-datos.md). Dónde quedan el nombre y el teléfono mientras se paga depende de la decisión pendiente sobre apartar el turno.

## Contratos

Siguen las [convenciones](../../contratos.md). La pasarela de pagos está por elegir: [POR ACLARAR: qué pasarela de pagos se usa]

`GET /api/turnos?fecha={fecha}`

- Entrada: `fecha`.
- Salida: 200 con los turnos libres de ese día (`id`, `fecha`, `hora`). No incluye datos de reservas.

`POST /api/reservas`

- Entrada: `turno_id`, `nombre` y `telefono`.
- Salida: 201 con la dirección de la página de pago. El monto de la seña lo calcula el servidor. Una petición repetida devuelve 200 con la misma dirección.

`POST /api/pagos/confirmacion`

- Lo llama la pasarela, no la persona.
- Entrada: el aviso de pago, con la referencia de la seña, en el formato de la pasarela.
- Salida: 200. Un aviso repetido no cambia nada.

| Error | Código | Cuándo |
|---|---|---|
| 400 | `dato_invalido` | Falta un dato o no tiene el formato |
| 401 | `aviso_no_autentico` | El aviso de pago no se puede comprobar que venga de la pasarela |
| 404 | `turno_no_encontrado` | El turno no existe |
| 409 | `turno_no_disponible` | El turno ya está reservado o su hora ya pasó |
| 502 | `pasarela_no_disponible` | La pasarela no responde al iniciar el pago |

## Seguridad propia

| Abuso | Control |
|---|---|
| Cambiar el monto para pagar menos | El servidor calcula la seña y comprueba que lo pagado coincida |
| Fingir un aviso de pago para reservar sin pagar | El servidor comprueba que el aviso venga de la pasarela antes de marcar el turno |
| Averiguar quién reservó | La consulta de turnos solo devuelve los libres, sin datos de personas |
| Meter código en el nombre | El nombre se muestra como texto y tiene un largo máximo de 80 caracteres |
| Llenar la web de intentos de reserva sin pagar | El servidor limita los intentos seguidos desde un mismo origen. Si el turno se aparta, depende además de la decisión pendiente |

Las claves de la pasarela se guardan como secretos del servidor. Lo demás está en [seguridad](../../seguridad.md).

## Diagramas

El camino de la reserva:

```mermaid
flowchart TD
  elige["Elige un día y un turno libre"] --> datos{"¿Nombre y teléfono válidos?"}
  datos -- "no" --> corregir["Marca el campo y explica"]
  datos -- "sí" --> libre{"¿Sigue disponible?"}
  libre -- "no" --> otro["Avisa y muestra los turnos libres"]
  libre -- "sí" --> inicia{"¿Responde la pasarela?"}
  inicia -- "no" --> despues["Pide intentarlo en unos minutos"]
  inicia -- "sí" --> paga{"¿Pago confirmado?"}
  paga -- "no" --> sinReserva["El turno no queda reservado"]
  paga -- "sí" --> todavia{"¿El turno puede ser suyo?"}
  todavia -- "sí" --> reserva["Lo marca como reservado"]
  todavia -- "no" --> pendiente["No lo reserva; la seña está por aclarar"]
```

El pago entre la web y la pasarela:

```mermaid
sequenceDiagram
  participant Persona as Quien reserva
  participant Web as Aplicación web
  participant Pasarela as Pasarela de pagos
  Persona->>Web: elige turno y pide pagar
  Web->>Pasarela: crea la seña del 30 %
  alt responde
    Pasarela-->>Web: referencia y página de pago
    Web-->>Persona: la envía a pagar
    Persona->>Pasarela: paga
    Pasarela->>Web: avisa el resultado
    alt pago confirmado y turno disponible
      Web->>Web: marca el turno como reservado
    else pago rechazado
      Web->>Web: no reserva el turno
    end
  else no responde
    Web-->>Persona: pide intentarlo más tarde
  end
```
