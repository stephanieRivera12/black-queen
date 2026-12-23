---
nombre: Móvil con React Native
grupo: lenguaje
revisado: 2026-12-23
---

## En una frase
Aplicaciones nativas para Android e iOS escritas en JavaScript o TypeScript con React; Expo facilita el trabajo.

## Conviene cuando
- El equipo sabe JavaScript, TypeScript o React y necesita una aplicación instalada.
- Se usan funciones del teléfono, como la cámara, que tienen bibliotecas ya hechas.
- Se quiere una sola base de código para las dos plataformas.

## No conviene cuando
- Una web que se abre en el navegador del teléfono cubre la necesidad.
- Lo central depende de funciones nativas sin biblioteca y nadie puede escribirlas.

## Qué cuesta
- Para lo que ninguna biblioteca cubre hay que escribir módulos en los lenguajes de cada plataforma.
- La cámara se prueba en un teléfono real.
- Funcionar sin conexión exige base en el teléfono y sincronizar; las herramientas para eso aún maduran.

## Hasta dónde escala y qué se cambia después
- Aviso: dos teléfonos cambian el mismo dato sin conexión. Siguiente paso: definir por dato quién gana.
- Aviso: una pantalla va lenta por trabajo pesado. Siguiente paso: pasar esa parte a un módulo nativo.

## Combina con
- `persistencia/sqlite.md`: datos en el teléfono.
- `lenguaje/node-api.md`: la API en el mismo lenguaje.
- `codigo/capas.md`: las pantallas no hablan directo con el guardado.

## Errores comunes
- Tratar la falta de conexión como un error en vez de un estado normal.
- Pedir permiso de cámara sin explicar para qué.
- Dejar la cámara activa en pantallas que ya no se ven.

## Fuentes
- React Native, Introduction: https://reactnative.dev/docs/getting-started (consultado el 2026-12-23)
- React Native, Native Platform: https://reactnative.dev/docs/native-platform (consultado el 2026-12-23)
- Expo, Camera: https://docs.expo.dev/versions/latest/sdk/camera/ (consultado el 2026-12-23)
- Expo, Local-first architecture: https://docs.expo.dev/guides/local-first/ (consultado el 2026-12-23)
