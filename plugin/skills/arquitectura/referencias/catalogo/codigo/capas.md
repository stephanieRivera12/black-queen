---
nombre: Capas
grupo: codigo
revisado: 2026-12-22
---

## En una frase
El código se separa en presentación, reglas y acceso a datos. Los cimientos del proyecto piden además, desde el primer día, que las reglas declaren qué necesitan y el acceso a datos lo cumpla.

## Conviene cuando
- La aplicación muestra, valida y guarda información, con reglas moderadas: una agenda de citas, un control de inventario.
- Quien programa quiere pensar en una cosa a la vez: la pantalla, la regla o el dato.
- La misma regla la usan varias entradas, como una web y una app móvil.

## No conviene cuando
- Un producto grande donde cada capa ya es enorme: arriba conviene partir por área del negocio (pedidos, cobros).
- Cada capa la tendría un equipo distinto: un cambio pequeño cruza varios equipos.

## Qué cuesta
- Añadir un campo suele tocar las tres capas.
- Una interfaz por cada cosa que las reglas piden a los datos.

## Hasta dónde escala y qué se cambia después
- Aviso: una capa es tan grande que cuesta encontrar las cosas.
- Siguiente paso: módulos por área del negocio, cada uno con sus capas por dentro.

## Combina con
- `despliegue/monolito-modular.md`: las capas van dentro de cada módulo.
- `comunicacion/directa.md`: una capa llama a la siguiente en el mismo programa.

## Errores comunes
- Poner reglas del negocio en las pantallas o en las consultas.
- Que las reglas dependan de la base de datos, en vez de definir lo que necesitan y que datos lo cumpla.
- Organizar los equipos por capa.

## Carpetas
```
src/
  presentacion/   pantallas y controladores
  dominio/        reglas e interfaces; no importa el framework ni la base
  datos/          implementa esas interfaces
  arranque/       conecta los datos con las reglas
```

## Dependencias
| Parte | Dónde vive | Puede usar |
|---|---|---|
| Reglas del negocio | `src/dominio/` | Nada |
| Presentación | `src/presentacion/` | Reglas del negocio |
| Datos | `src/datos/` | Reglas del negocio |
| Arranque | `src/arranque/` | Todo |

## Fuentes
- Martin Fowler, Presentation Domain Data Layering: https://martinfowler.com/bliki/PresentationDomainDataLayering.html (consultado el 2026-12-22)
- Microsoft Learn, Common web application architectures: https://learn.microsoft.com/en-us/dotnet/architecture/modern-web-apps-azure/common-web-application-architectures (consultado el 2026-12-22)
