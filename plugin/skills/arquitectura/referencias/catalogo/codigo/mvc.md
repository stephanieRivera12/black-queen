---
nombre: MVC del framework
grupo: codigo
revisado: 2026-12-22
---

## En una frase
Se sigue la organización que trae el framework (modelo, vista y controlador). Los cimientos del proyecto piden además las reglas aparte, sin depender de la base de datos ni del framework.

## Conviene cuando
- El framework elegido ya viene así, como Ruby on Rails o ASP.NET Core MVC.
- Es una web de pantallas y formularios, con reglas sencillas.
- Importa avanzar rápido siguiendo convenciones en vez de decidir cada carpeta.

## No conviene cuando
- Un producto con muchas áreas del negocio: cada una queda repartida entre las carpetas de modelos, vistas y controladores.
- Las reglas son el centro del producto: la forma del framework aporta poco.

## Qué cuesta
- El diseño queda atado a las convenciones del framework.
- Hay que sacar las reglas de modelos y controladores, y poner una interfaz entre ellas y los datos.

## Hasta dónde escala y qué se cambia después
- ASP.NET Core permite partir una app grande en áreas, cada una con su MVC.
- Aviso: un cambio en una parte rompe pruebas de otra, o cuesta ubicar el código de un área. Siguiente paso: reorganizar por área del negocio con límites, como hizo Shopify con su app Rails.

## Combina con
- `despliegue/monolito-modular.md`: es la forma natural de publicarlo.
- `comunicacion/directa.md`: el controlador llama a las reglas en el mismo programa.

## Errores comunes
- Llamar MVC a cualquier separación: es un patrón que se cita mal con frecuencia.
- Escribir las reglas en el controlador, en la vista o dentro de los modelos del framework, o que llamen directo a la base o a un servicio externo.

## Carpetas
```
app/             models/, views/ y controllers/ son de Rails; el resto lo agrega el proyecto
  models/        solo leen y guardan datos con el framework
  dominio/       reglas en clases simples e interfaces que necesitan
  adaptadores/   cumplen esas interfaces con models/ o servicios externos
  views/         pantallas
  controllers/   reciben las peticiones
  arranque/      conecta los adaptadores con las reglas
```

## Dependencias
| Parte | Dónde vive | Puede usar |
|---|---|---|
| Reglas del negocio | `app/dominio/` | Nada |
| Modelos | `app/models/` | Nada |
| Adaptadores | `app/adaptadores/` | Modelos, Reglas del negocio |
| Vistas | `app/views/` | Nada |
| Controladores | `app/controllers/` | Reglas del negocio, Vistas |
| Arranque | `app/arranque/` | Todo |

## Fuentes
- Ruby on Rails Guides, Getting Started: https://guides.rubyonrails.org/getting_started.html (consultado el 2026-12-22)
- Microsoft Learn, Overview of ASP.NET Core MVC: https://learn.microsoft.com/en-us/aspnet/core/mvc/overview (consultado el 2026-12-22)
- Martin Fowler, GUI Architectures: https://martinfowler.com/eaaDev/uiArchs.html (consultado el 2026-12-22)
- Shopify Engineering, Deconstructing the Monolith: https://shopify.engineering/deconstructing-monolith-designing-software-maximizes-developer-productivity (consultado el 2026-12-22)
