# Modelo de datos

## Entidades

### Negocio

Quien fía y programa los recordatorios. Tiene una sola cuenta.

| Campo | Qué es |
|---|---|
| id | Identificador |
| nombre | Nombre que ve el cliente en el mensaje |
| correo | Para iniciar sesión; no se repite |
| clave_cifrada | Huella de la contraseña, nunca la contraseña |
| zona_horaria | Para saber qué día y hora son para el negocio |

### Cliente

Persona que debe un pago a un negocio.

| Campo | Qué es |
|---|---|
| id | Identificador |
| negocio_id | Negocio al que pertenece |
| nombre | Cómo lo llama el negocio |
| telefono | Número de WhatsApp; no se repite dentro del negocio |
| acepta_mensajes | Pasa a no cuando pide dejar de recibirlos |

### Recordatorio

Un aviso de pago para un cliente en una fecha.

| Campo | Qué es |
|---|---|
| id | Identificador |
| cliente_id | A quién se avisa |
| monto | Cuánto debe |
| vence_el | Fecha de vencimiento |
| enviar_el | Fecha en que sale el aviso |
| estado | programado, enviado, fallido o cancelado |
| intentos | Envíos probados; como máximo dos |
| pagado | Lo marca el negocio |

## Relaciones

```mermaid
erDiagram
  Negocio ||--o{ Cliente : tiene
  Cliente ||--o{ Recordatorio : recibe
  Negocio {
    uuid id
    string nombre
    string correo
    string clave_cifrada
    string zona_horaria
  }
  Cliente {
    uuid id
    uuid negocio_id
    string nombre
    string telefono
    boolean acepta_mensajes
  }
  Recordatorio {
    uuid id
    uuid cliente_id
    decimal monto
    date vence_el
    date enviar_el
    string estado
    int intentos
    boolean pagado
  }
```

Cómo cambia un recordatorio:

```mermaid
stateDiagram-v2
  [*] --> programado
  programado --> enviado : sale el mensaje
  programado --> fallido : falla también el reintento
  programado --> cancelado : pago o baja del cliente
  enviado --> fallido : WhatsApp avisa que no llegó
```

Reglas que siempre se cumplen:

- La fecha de envío es futura al programar.
- No se programa nada para un cliente que no acepta mensajes.
- Un recordatorio no se envía dos veces con éxito.
- Marcar un pago cancela los recordatorios pendientes de ese cliente.

## Datos sensibles y conservación

| Dato | Por qué es sensible | Cuánto se conserva |
|---|---|---|
| Nombre y teléfono del cliente | Identifican a una persona | Hasta que pida el borrado; se borra en 30 días como máximo |
| Montos y fechas | Revelan una deuda | Lo mismo que el cliente |
| Correo y huella de la contraseña | Dan acceso a la cuenta | Mientras el negocio use el producto |

Borrar un cliente borra sus recordatorios. Las copias de seguridad caducan antes de 30 días.
