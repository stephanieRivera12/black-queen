---
nombre: MVC del framework
grupo: codigo
revisado: 2026-12-22
---

## En una frase
Se sigue la organización que trae el framework: modelo (datos y reglas), vista (pantalla) y controlador (recibe cada petición).

## Conviene cuando
- El framework elegido ya viene así, como Ruby on Rails o ASP.NET Core MVC.
- Es una web de pantallas y formularios, con reglas sencillas.
- Importa avanzar rápido siguiendo convenciones en vez de decidir cada carpeta.

## No conviene cuando
- Un producto con muchas áreas del negocio: cada una queda repartida entre las carpetas de modelos, vistas y controladores.
- Las reglas son el centro del producto y deben vivir sin el framework.

## Qué cuesta
- El diseño queda atado a las convenciones del framework.
- Hay que vigilar que los controladores no acumulen lógica.

## Hasta dónde escala y qué se cambia después
- ASP.NET Core permite partir una app grande en áreas, cada una con su MVC.
- Aviso: un cambio en una parte rompe pruebas de otra, o cuesta ubicar el código de un área.
- Siguiente paso: reorganizar por área del negocio con límites, como hizo Shopify con su app Rails.

## Combina con
- `despliegue/monolito-modular.md`: es la forma natural de publicarlo.
- `comunicacion/directa.md`: el controlador llama al modelo en el mismo programa.

## Errores comunes
- Reglas del negocio en el controlador o en la vista.
- Llamar MVC a cualquier separación: es un patrón que se cita mal con frecuencia.
- Que las reglas delicadas llamen directo a servicios externos: ponlas en clases aparte y llega a lo externo por una abstracción.

## Carpetas
```
app/
  models/        datos y reglas
  views/         pantallas
  controllers/   reciben las peticiones
```
Se usan los nombres del framework; este ejemplo es el de Rails.

## Fuentes
- Ruby on Rails Guides, Getting Started: https://guides.rubyonrails.org/getting_started.html (consultado el 2026-12-22)
- Microsoft Learn, Overview of ASP.NET Core MVC: https://learn.microsoft.com/en-us/aspnet/core/mvc/overview (consultado el 2026-12-22)
- Martin Fowler, GUI Architectures: https://martinfowler.com/eaaDev/uiArchs.html (consultado el 2026-12-22)
- Shopify Engineering, Deconstructing the Monolith: https://shopify.engineering/deconstructing-monolith-designing-software-maximizes-developer-productivity (consultado el 2026-12-22)
