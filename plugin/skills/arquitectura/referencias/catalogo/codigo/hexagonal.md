---
nombre: Hexagonal (puertos y adaptadores)
grupo: codigo
revisado: 2026-12-22
---

## En una frase
Las reglas quedan en el centro y todo lo externo entra o sale por una interfaz (puerto) con una pieza que la conecta (adaptador).

## Conviene cuando
- Las reglas son complejas y hay que probarlas sin pantalla ni base de datos: liquidaciones, cupos, estados de un pedido.
- Lo mismo se usa desde una persona, otro programa y un proceso por lotes.
- Un módulo depende de servicios que pueden caerse o cambiar y sus reglas deben seguir probándose.

## No conviene cuando
- Pantallas que solo crean, listan y editan registros: las interfaces repiten lo que ya hace el framework.
- Un prototipo para validar una idea, sin reglas propias todavía.
- Lo único delicado es un servicio externo, como los pagos: basta un puerto alrededor de él, sin reorganizar el resto.

## Qué cuesta
- Una interfaz y al menos un adaptador por cada cosa externa.
- Código de arranque que conecta cada adaptador con su puerto.

## Hasta dónde escala y qué se cambia después
- Crece sumando adaptadores sin tocar las reglas: otra entrada, otro proveedor.
- Aviso: el centro mezcla áreas del negocio que no se relacionan. Siguiente paso: un módulo por área, cada uno con sus puertos.

## Combina con
- `despliegue/monolito-modular.md`: puede usarse solo en el módulo con reglas complejas.
- `codigo/slices-verticales.md`: slices para lo simple, hexagonal para lo delicado.

## Errores comunes
- Un puerto por cada caso de uso: salen cientos. El autor prefiere pocos, de dos a cuatro.
- Puertos que hablan el idioma de una tecnología y no el propósito de la conversación.
- Dejar que las reglas se cuelen en la interfaz de usuario.

## Carpetas
```
src/
  dominio/        reglas
  aplicacion/     casos de uso y puertos (interfaces)
  adaptadores/    web, base de datos, servicios externos
  arranque/       conecta adaptadores con puertos
```

## Dependencias
| Parte | Dónde vive | Puede usar |
|---|---|---|
| Reglas del negocio | `src/dominio/` | Nada |
| Casos de uso | `src/aplicacion/` | Reglas del negocio |
| Adaptadores | `src/adaptadores/` | Casos de uso, Reglas del negocio |
| Arranque | `src/arranque/` | Todo |

## Fuentes
- Alistair Cockburn, Hexagonal architecture: https://alistair.cockburn.us/hexagonal-architecture/ (consultado el 2026-12-22)
- Microsoft Learn, Common web application architectures: https://learn.microsoft.com/en-us/dotnet/architecture/modern-web-apps-azure/common-web-application-architectures (consultado el 2026-12-22)
- Jimmy Bogard, Vertical Slice Architecture (críticas a las abstracciones): https://www.jimmybogard.com/vertical-slice-architecture/ (consultado el 2026-12-22)
- Shopify Engineering, Deconstructing the Monolith (no diseñar de más al empezar): https://shopify.engineering/deconstructing-monolith-designing-software-maximizes-developer-productivity (consultado el 2026-12-22)
