# Modelo de datos

## Entidades

### Turno

Una hora de cancha: fecha, hora y estado, libre o reservado.

### Reserva

Quién tomó un turno: nombre, teléfono y la referencia de la seña en la pasarela.

## Relaciones

```mermaid
erDiagram
  Turno ||--o| Reserva : tiene
  Turno {
    uuid id
    date fecha
    time hora
    string estado
  }
  Reserva {
    uuid id
    uuid turno_id
    string nombre
    string telefono
    string referencia_pago
  }
```

## Datos sensibles y conservación

| Dato | Por qué es sensible | Cuánto se conserva |
|---|---|---|
| Nombre y teléfono | Identifican a una persona | Un año |
