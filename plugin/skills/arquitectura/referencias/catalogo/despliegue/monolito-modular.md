---
nombre: Monolito modular
grupo: despliegue
revisado: 2026-12-22
---

## En una frase
Un solo programa que se publica entero, partido por dentro en módulos con límites que se respetan.

## Conviene cuando
- Es un producto nuevo y todavía no se sabe bien dónde están sus fronteras.
- Lo construye una persona o un equipo pequeño.
- Se quiere un solo repositorio, una sola publicación y llamadas directas entre partes.

## No conviene cuando
- Varios equipos se estorban al publicar el mismo programa y ya no se puede modificar con comodidad.
- Una parte necesita crecer mucho más que el resto y copiar el programa entero no sirve.

## Qué cuesta
- Disciplina: sin control, los límites entre módulos se rompen con facilidad.
- Si hay que escalar, se copia el programa completo.

## Hasta dónde escala y qué se cambia después
- Primero se agregan copias del programa detrás de un balanceador.
- Aviso: cambios pequeños rompen pruebas lejanas, o entender un área exige entenderlo todo. Siguiente paso: reforzar los límites.
- Aviso: un módulo necesita crecer o publicarse solo. Siguiente paso: sacarlo como servicio, desde los bordes.

## Combina con
- `codigo/capas.md`, `codigo/slices-verticales.md` o `codigo/mvc.md` dentro de cada módulo.
- `codigo/hexagonal.md` solo en el módulo con reglas complejas.
- `comunicacion/directa.md` entre módulos; `comunicacion/eventos-y-colas.md` para trabajo lento.

## Errores comunes
- Llamarlo modular sin interfaz pública por módulo.
- Que un módulo lea o escriba los datos de otro, aunque compartan base de datos.
- Creer que después se podrá partir en servicios sin haber cuidado los módulos.

## Fuentes
- Martin Fowler, Monolith First: https://martinfowler.com/bliki/MonolithFirst.html (consultado el 2026-12-22)
- Martin Fowler, Microservice Premium: https://martinfowler.com/bliki/MicroservicePremium.html (consultado el 2026-12-22)
- Shopify Engineering, Deconstructing the Monolith: https://shopify.engineering/deconstructing-monolith-designing-software-maximizes-developer-productivity (consultado el 2026-12-22)
- Microsoft Learn, Common web application architectures: https://learn.microsoft.com/en-us/dotnet/architecture/modern-web-apps-azure/common-web-application-architectures (consultado el 2026-12-22)
