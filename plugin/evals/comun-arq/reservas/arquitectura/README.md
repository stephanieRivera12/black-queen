# Turnos de Cancha Las Acacias

## Qué es

Una web para reservar un turno de cancha pagando una seña.

## Cómo está construido

```mermaid
flowchart TD
  jugadora["Quien reserva"] --> web["Aplicación web"]
  web --> datos[("PostgreSQL")]
  web --> pasarela["Pasarela de pagos"]
```

| Parte | Qué usamos | Por qué | Qué descartamos | Decisión |
|---|---|---|---|---|
| Web | Next.js | Un solo código en el lenguaje que se sabe | Dos aplicaciones separadas | ADR-001 |
| Datos | PostgreSQL | Impide turnos dobles | Una hoja de cálculo | ADR-002 |

## Dónde seguir

- [Cómo funciona el sistema](rfc.md)
- [Qué datos se guardan](modelo-de-datos.md)
