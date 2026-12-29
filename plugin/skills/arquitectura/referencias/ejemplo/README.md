# Recordatorios de pago por WhatsApp

## Qué es

Un negocio que vende a crédito programa el recordatorio una vez. En la fecha elegida, su cliente lo recibe por WhatsApp.

## Cómo está construido

Es una sola aplicación que arranca dos procesos: la web y el envío.

```mermaid
flowchart TD
  negocio["Negocio"] --> web
  subgraph app["Aplicación (un solo código)"]
    web["Proceso web"]
    envio["Proceso de envío"]
  end
  web --> datos[("PostgreSQL")]
  envio --> datos
  envio --> canal["WhatsApp para empresas"]
  canal --> cliente["Cliente"]
  canal -- "respuestas y estado" --> web
```

| Parte | Qué usamos | Por qué | Qué descartamos | Decisión |
|---|---|---|---|---|
| Organización | Monolito modular | Menos piezas que pagar y vigilar | Servicios separados o funciones sin servidor | ADR-001 |
| Datos | PostgreSQL | Cada negocio ve solo lo suyo | SQLite o MongoDB | ADR-002 |
| Lenguaje | TypeScript | La web y el envío comparten reglas | Un lenguaje para cada proceso | [RFC](rfc.md#decisiones) |
| Inicio de sesión | Correo y contraseña, una cuenta por negocio | Saber quién pide los datos | Varias cuentas por negocio | [RFC](rfc.md#decisiones) |
| WhatsApp | API oficial para empresas | Es el canal que exige el producto | Un intermediario | [RFC](rfc.md#decisiones) |
| Cola de envíos | La tabla de recordatorios | No suma otra pieza | Un sistema de colas aparte | [RFC](rfc.md#decisiones) |
| Alojamiento | Render, una plataforma administrada | Nadie tiene que cuidar servidores | Servidor propio | [RFC](rfc.md#decisiones) |

## Dónde seguir

- [Cómo funciona el sistema](rfc.md)
- [Qué datos se guardan](modelo-de-datos.md)
- [Cómo se protegen](seguridad.md)
- [Cómo se comunican las partes](contratos.md)
- [Programar un recordatorio](funcionalidades/F-001-programar-recordatorio/ficha.md)
- [Enviar el recordatorio y avisar si falla](funcionalidades/F-002-enviar-recordatorio/ficha.md)
- [Dejar de recibir mensajes](funcionalidades/F-003-dejar-de-recibir/ficha.md)
- [Ver el estado de los recordatorios](funcionalidades/F-004-ver-estado/ficha.md)
- [Registrar que un cliente pagó](funcionalidades/F-005-registrar-pago/ficha.md)
