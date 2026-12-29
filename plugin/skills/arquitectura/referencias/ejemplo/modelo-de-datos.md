# Modelo de datos

## Entidades

### Negocio

Quien fía y programa los recordatorios. Tiene una sola cuenta.

| Campo | Qué es |
|---|---|
| id | Identificador |
| nombre | Nombre que ve el cliente en el mensaje |
| correo | Para iniciar sesión; no se repite |
| huella_clave | Huella de la contraseña, nunca la contraseña |
| zona_horaria | Para saber qué día y hora son para el negocio |

### Cliente

Persona que debe un pago a un negocio.

| Campo | Qué es |
|---|---|
| id | Identificador |
| negocio_id | Negocio al que pertenece |
| nombre | Cómo lo llama el negocio |
| telefono | Número de WhatsApp; no se repite dentro del negocio |
| acepta_mensajes | Sí al registrarlo, cuando el negocio confirma que aceptó. Pasa a no si pide la baja |

### Recordatorio

Un aviso de pago para un cliente en una fecha.

| Campo | Qué es |
|---|---|
| id | Identificador |
| cliente_id | A quién se avisa |
| negocio_id | El mismo de su cliente. Deja ordenar la lista de un negocio sin mirar las demás |
| monto | Cuánto debe |
| vence_el | Fecha de vencimiento |
| enviar_el | Fecha en que sale el aviso |
| estado | programado, enviando, enviado, fallido o cancelado |
| enviando_desde | Cuándo pasó a enviando. Sirve para saber si el envío quedó abandonado |
| intentos | Envíos probados; como máximo dos |
| pagado_el | Día en que el negocio lo marcó como pagado; vacío si no lo ha hecho |
| pago_registrado | Sí si el negocio marcó un pago de ese cliente cuando este recordatorio ya existía. Ya no se vuelve a enviar |
| mensaje_id | El que devuelve WhatsApp al enviar, para reconocer sus avisos |

## Relaciones

```mermaid
erDiagram
  Negocio ||--o{ Cliente : tiene
  Cliente ||--o{ Recordatorio : recibe
  Negocio {
    uuid id
    string nombre
    string correo
    string huella_clave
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
    uuid negocio_id
    decimal monto
    date vence_el
    date enviar_el
    string estado
    datetime enviando_desde
    int intentos
    date pagado_el
    boolean pago_registrado
    string mensaje_id
  }
```

Cómo cambia un recordatorio:

```mermaid
stateDiagram-v2
  [*] --> programado
  programado --> enviando : le toca y se puede enviar
  programado --> fallido : venció sin enviarse
  programado --> cancelado : pago o baja del cliente
  enviando --> enviado : WhatsApp lo acepta
  enviando --> programado : no salió y queda reintento
  enviando --> fallido : sin respuesta, plazo vencido o sin reintento
  fallido --> enviado : WhatsApp lo confirma después
  enviado --> programado : no llegó y queda reintento
  enviado --> fallido : no llegó y no se reintenta
```

Reglas que siempre se cumplen:

- La fecha de envío es futura al programar y el vencimiento no es anterior a ella.
- No hay dos recordatorios programados con el mismo cliente, monto, vencimiento y fecha de aviso. Los demás estados no cuentan.
- Un teléfono no se repite entre los clientes de un mismo negocio.
- Para registrar un cliente, el negocio confirma que esa persona aceptó recibir mensajes.
- Solo la baja del cliente apaga esa aceptación, y el negocio no puede volver a encenderla.
- No se programa nada para un cliente que no acepta mensajes.
- Solo se envía lo que sigue programado, sin vencer, sin pago registrado y de un cliente que acepta.
- Un recordatorio no se envía dos veces con éxito: pasa a enviando antes de pedirlo.
- Lo que lleva más de cinco minutos en enviando pasa a fallido y no se reintenta.
- Marcar un pago cancela los programados de ese cliente y ningún otro suyo se vuelve a intentar.

## Datos sensibles y conservación

| Dato | Por qué es sensible | Cuánto se conserva |
|---|---|---|
| Nombre y teléfono del cliente | Identifican a una persona | Hasta que pida el borrado; se borra en 30 días como máximo |
| Montos, fechas y día del pago | Revelan una deuda | Lo mismo que el cliente |
| Correo y huella de la contraseña | Dan acceso a la cuenta | Mientras el negocio use el producto |

Borrar un cliente borra sus recordatorios. Las copias de seguridad caducan antes de 30 días.
