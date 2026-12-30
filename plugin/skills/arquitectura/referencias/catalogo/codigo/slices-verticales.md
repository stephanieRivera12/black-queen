---
nombre: Slices verticales
grupo: codigo
revisado: 2026-12-22
---

## En una frase
El código se agrupa por lo que se le pide al sistema (reservar cita, anular pedido), con todo lo que necesita junto.

## Conviene cuando
- Hay muchas acciones distintas y poco parecidas entre sí.
- Una funcionalidad nueva debería agregar código sin tocar lo que ya funciona.
- Cada acción tiene una dificultad distinta: unas solo leen, otras tienen reglas.

## No conviene cuando
- El equipo no sabe reconocer código que pide reorganizarse: la lógica se queda amontonada.
- Se quiere una forma única y obligatoria de resolver todo, como controlador, servicio y repositorio.

## Qué cuesta
- No hay una forma única: cada slice decide cómo resolverse.
- Hay que refactorizar a tiempo, moviendo la regla compleja al dominio.

## Hasta dónde escala y qué se cambia después
- Se empieza cada slice simple y se complica solo el que lo pide.
- Aviso: la misma regla aparece en varios slices. Siguiente paso: llevarla a un dominio compartido.

## Combina con
- `comunicacion/cqrs.md`: separar pedidos que leen de pedidos que escriben sale casi solo.
- `codigo/hexagonal.md`: en el slice o módulo con reglas delicadas.
- `despliegue/monolito-modular.md`: los slices viven dentro de cada módulo.

## Errores comunes
- Que un slice use las piezas internas de otro.
- Crear una capa compartida de repositorios y servicios "por si acaso".
- Entender que sin capas ya no hace falta abstraer la base de datos y los servicios externos: los cimientos del proyecto lo siguen pidiendo.

## Carpetas
```
src/
  funcionalidades/
    reservar-cita/   entrada, validación, lógica y datos
    anular-cita/
  dominio/           solo reglas que varios slices comparten
  infraestructura/   implementa lo que piden los slices
  arranque/          conecta la infraestructura con los slices
```

## Dependencias
| Parte | Dónde vive | Puede usar |
|---|---|---|
| Reglas del negocio | `src/dominio/` | Nada |
| Cada slice | `src/funcionalidades/` | Reglas del negocio |
| Infraestructura | `src/infraestructura/` | Cada slice, Reglas del negocio |
| Arranque | `src/arranque/` | Todo |

Un slice no usa a otro.

## Fuentes
- Jimmy Bogard, Vertical Slice Architecture: https://www.jimmybogard.com/vertical-slice-architecture/ (consultado el 2026-12-22)
