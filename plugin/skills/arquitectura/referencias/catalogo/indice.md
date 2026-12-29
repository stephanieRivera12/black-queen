# Índice del catálogo

Sirve para elegir candidatas sin leer todas las fichas. Toma las señales del PRD, pregunta solo las que falten y puedan cambiar la elección, y lee solo las fichas candidatas. El catálogo orienta, no limita: si conviene algo que no está, se investiga en fuentes oficiales y se propone agregarlo.

Las señales, las tablas y la forma de combinar son criterio propio de black-queen. Las `Fuentes` de cada ficha respaldan lo que dice sobre su patrón, no estas reglas de elección ni los ejemplos.

## Señales y qué preguntar

| Señal | Qué preguntar si el PRD no lo dice |
|---|---|
| Quién usa el producto y cómo entra (web, móvil, otro programa) | ¿Quién lo va a usar y desde dónde? ¿Otro sistema también le pedirá cosas? |
| Qué tan complejas son las reglas | ¿Hay cálculos, estados o excepciones, o sobre todo se registra y se consulta? |
| Forma de los datos | ¿Qué cosas se guardan y cómo se relacionan? |
| Consistencia | ¿Qué pasa si un dato se duplica o se ve desactualizado un momento? |
| Volumen y picos | ¿Cuántas personas a la vez? ¿Hay fechas u horas en que entran todas juntas? |
| Tiempo real | ¿Alguien debe ver un cambio al instante, sin recargar? |
| Trabajo lento o programado | ¿Hay envíos, reportes, importaciones o tareas a una hora fija? ¿Cuánto tardan? |
| Tamaño del equipo | ¿Cuántas personas lo construyen y en cuántos equipos? |
| Lo que sabe el equipo | ¿Qué lenguajes, frameworks y servicios ya manejan? |
| Quién opera | ¿Alguien puede cuidar servidores, publicaciones y alertas? |
| Aparecer en buscadores | ¿Debe encontrarse desde un buscador? |
| Normativa | ¿Se guardan datos de salud, pagos o menores? ¿Hay reglas sobre dónde guardarlos? |
| Presupuesto | ¿Cuánto se puede gastar al mes? |

Regla de partida: se empieza por la base simple, que es la primera fila de cada tabla. Cada fila siguiente exige su señal concreta y cambia solo la parte del producto que la pide. La recomendación nombra esa señal.

## Organización del código

| Señal | Candidatas | Descarta |
|---|---|---|
| Base: el framework elegido ya trae su forma | `codigo/mvc.md` | Reorganizar lo que el framework ya resuelve |
| Sitio de contenido sin reglas de negocio | Ninguna división más: la que trae el framework | `codigo/capas.md` |
| Base: el framework no trae forma | `codigo/capas.md` | `codigo/slices-verticales.md` de entrada |
| Un módulo con reglas complejas que hay que probar solas, o un servicio externo que puede caerse o cambiar | `codigo/hexagonal.md` | Hexagonal en todo el producto |
| Muchas acciones que no se parecen y un equipo que sabe refactorizar | `codigo/slices-verticales.md` | `codigo/capas.md` como división principal |

Traen forma Django y ASP.NET Core con MVC. En Next.js, Nuxt, SvelteKit, Node, FastAPI, Spring, Go, React Native y Flutter la forma de las reglas la pone el proyecto: capas.

En la fila de hexagonal, las reglas complejas piden hexagonal en su módulo; un servicio externo pide solo un puerto alrededor de ese servicio. El resto sigue en la base.

## Forma de desplegar

| Señal | Candidatas | Descarta |
|---|---|---|
| Base: producto nuevo, equipo pequeño o fronteras poco claras | `despliegue/monolito-modular.md` | `despliegue/microservicios.md` |
| Uso ocasional o a ráfagas, y además tareas cortas, y además nadie que cuide servidores | `despliegue/serverless.md` | `despliegue/microservicios.md` |
| Varios equipos, y además sistema grande con fronteras estables, y además operación automatizada | `despliegue/microservicios.md` | `despliegue/serverless.md` si hay procesos largos |

Si se cumplen la base y las tres señales de serverless, gana serverless para publicar y se conservan los módulos del monolito.

## Comunicación

| Señal | Candidatas | Descarta |
|---|---|---|
| Base: se pide algo y se espera la respuesta | `comunicacion/directa.md` | Colas y CQRS de entrada |
| Una tarea concreta que la persona no puede quedarse esperando, o que no cabe en su ventana de tiempo, o que hay que reintentar por separado, o cuyo pico supera lo que aguanta la parte lenta | `comunicacion/eventos-y-colas.md` | Colas para las demás tareas |
| Excepción: una parte con reglas complejas al escribir y consultas de forma muy distinta, o lecturas medidas que un solo modelo ya no aguanta | `comunicacion/cqrs.md` | CQRS en el resto del sistema, o por unos pocos reportes pesados |

Que algo sea por lotes, tenga picos o avise a varias partes no basta para poner una cola. Un proceso nocturno de una persona, que cabe en su horario y se puede relanzar entero, es una tarea programada.

## Lenguaje y framework

| Señal | Candidatas | Descarta |
|---|---|---|
| Base: una web con pantallas, en el lenguaje que el equipo ya domina | JavaScript o TypeScript: `lenguaje/nextjs.md`; Python: `lenguaje/django.md`; Java o Kotlin: `lenguaje/spring.md`; C#: `lenguaje/dotnet.md` | Cambiar de lenguaje por moda |
| Una web con pantallas y un equipo que ya domina otro framework de JavaScript o TypeScript | Vue: `lenguaje/vue.md`; Svelte: `lenguaje/svelte.md`; Angular: `lenguaje/angular.md` | Cambiarse a `lenguaje/nextjs.md` por moda |
| Pantallas detrás de un inicio de sesión que no deben salir en buscadores, y además el servidor es una API aparte | En el framework que ya se domina: `lenguaje/react-vite.md`, `lenguaje/vue.md` sin Nuxt o `lenguaje/angular.md` | `lenguaje/nextjs.md` |
| Contenido público que se lee mucho más de lo que se usa y debe aparecer en buscadores, con alguien que sabe JavaScript | `lenguaje/astro.md` | `lenguaje/nextjs.md` y `lenguaje/flutter.md` |
| Solo una API para una aplicación móvil u otro programa, en el lenguaje que el equipo ya domina | `lenguaje/node-api.md` (JavaScript o TypeScript), `lenguaje/fastapi.md` (Python), `lenguaje/spring.md` (Java o Kotlin), `lenguaje/dotnet.md` (C#) o `lenguaje/go.md` (Go) | `lenguaje/nextjs.md` y `lenguaje/django.md` |
| Cambios que alguien debe ver al instante, sin recargar, en una parte del producto | En el lenguaje que ya se domina: `lenguaje/node-api.md`, `lenguaje/fastapi.md`, `lenguaje/spring.md`, `lenguaje/dotnet.md` o `lenguaje/go.md` | `lenguaje/astro.md` para esa parte |
| Un servicio o herramienta que se reparte como un solo ejecutable, o una concurrencia medida que la base no aguanta | `lenguaje/go.md` | `lenguaje/nextjs.md` |
| Aplicación instalada en el teléfono: cámara, uso sin conexión | `lenguaje/react-native.md` (saben JavaScript o TypeScript) o `lenguaje/flutter.md` (saben Dart, o aceptan aprenderlo) | `lenguaje/nextjs.md` y `lenguaje/astro.md` |
| Un proceso sin pantallas ni pedidos: una tarea programada | Ningún framework: un programa en el lenguaje que ya se sabe | `lenguaje/nextjs.md`, `lenguaje/django.md` y `lenguaje/fastapi.md` |

Manda el lenguaje que ya se domina, salvo que el producto pida algo que ese lenguaje no da. Casos sin respuesta directa en la tabla:

- Un equipo que sabe TypeScript y no tiene preferencia entre frameworks: Next.js, o React con Vite si ya hay una API. Vue, Svelte y Angular se eligen porque el equipo los sabe, no por ser mejores.
- Quien no domina ningún lenguaje: TypeScript, un solo lenguaje para pantalla y servidor (Next.js; Astro si es contenido; React Native si es una aplicación instalada). Es criterio propio. Quien ya domina uno se queda con el suyo aunque dude.
- Un equipo de Java, Kotlin o C# que necesita una aplicación instalada: se le dice que el catálogo no tiene ficha de móvil en su lenguaje, se investiga en fuentes oficiales qué ofrece y se compara con `lenguaje/flutter.md`. La API sigue en su lenguaje.
- Un equipo que solo domina Go y necesita pantallas: Go para la API; las pantallas se deciden aparte: `lenguaje/react-vite.md`, porque el servidor ya existe.

## Persistencia

| Señal | Candidatas | Descarta |
|---|---|---|
| Base: datos que se relacionan entre sí, o aún no se sabe qué se preguntará | `persistencia/postgresql.md`; `persistencia/mysql.md` si ya se usa o el alojamiento lo trae | `persistencia/mongodb.md` y `persistencia/dynamodb.md` |
| Los datos viven en el dispositivo, o en un solo servidor con disco que permanece, pocas escrituras a la vez y sin quien administre una base | `persistencia/sqlite.md` | `persistencia/dynamodb.md` |
| Registros que se leen enteros, con campos que varían mucho y casi sin relaciones | `persistencia/mongodb.md` | `persistencia/sqlite.md` si hay varios servidores |
| Pocas consultas por clave, conocidas de antemano, con picos muy grandes, en un producto que ya está en AWS | `persistencia/dynamodb.md` | `persistencia/postgresql.md` para esa parte |
| Una lectura repetida y medida como lenta, o un estado que varias copias del programa comparten | `persistencia/redis.md` | Usarlo como único guardado |
| Buscar por relevancia o por parecido de significado, más de lo que da un filtro | `persistencia/busqueda-y-vectores.md` | Un motor aparte de entrada |
| No hace falta una base: el contenido se publica junto con el sitio, o un proceso solo toma archivos y deja archivos sin nada que consultar después | Sin base de datos: archivos del proyecto | `persistencia/postgresql.md` y `persistencia/mysql.md` |

DynamoDB queda fuera de la base porque no une tablas y pide conocer las consultas de antemano, no por falta de transacciones: las tiene.

Las filas de Redis y de búsqueda se suman a la base principal, no la reemplazan. Si no se puede aceptar un dato duplicado o atrasado (pagos, cupos), esa parte va en una base con transacciones.

## Alojamiento

| Señal | Candidatas | Descarta |
|---|---|---|
| Base: un programa web con su base de datos, sin nadie que cuide servidores | `alojamiento/contenedores.md` | `alojamiento/servidor-propio.md` |
| Web de Next.js con pedidos cortos y sin un proceso continuo del que dependa el producto | `alojamiento/vercel.md` | `alojamiento/servidor-propio.md` |
| Sitio estático o de contenido sin base de datos en un servidor, con lectores cerca o lejos | `alojamiento/cloudflare.md` | `alojamiento/contenedores.md` como programa encendido |
| Trabajo que llega por sucesos o a una hora, termina y no deja nada encendido | `alojamiento/google-cloud.md` o `alojamiento/aws.md` | `alojamiento/vercel.md` si puede ser largo |
| El equipo ya usa una nube, o la normativa exige controlar dónde se guardan los datos y dónde corre el código, los accesos y los contratos | `alojamiento/aws.md` o `alojamiento/google-cloud.md` | `alojamiento/cloudflare.md` |
| Poco presupuesto y nadie que opere | `alojamiento/contenedores.md`; `alojamiento/cloudflare.md` si es un sitio estático | `alojamiento/servidor-propio.md` |
| Presupuesto mensual fijo o datos en equipos propios, y además alguien que sabe operar | `alojamiento/servidor-propio.md` | `alojamiento/vercel.md` |

Si se cumplen varias filas, mandan en este orden: datos en equipos propios; normativa o nube que el equipo ya usa; el tipo de producto. Poco presupuesto sin nadie que opere solo descarta el servidor propio: entre plataformas administradas sigue mandando el tipo de producto.

Datos obligados a equipos propios y nadie que opere: el catálogo no tiene candidata; se le dice a la persona que hace falta quien opere o revisar la obligación antes de decidir, y esos datos no van a una plataforma administrada.

Con poco presupuesto se usan además las menos piezas posibles (un programa, una base, sin cola ni caché de entrada) y se comparan los niveles de entrada y precios vigentes antes de elegir.

La normativa y el presupuesto se comprueban en la documentación y los precios vigentes al decidir; el catálogo no los guarda.

## Cómo se combinan

Los seis grupos se eligen por separado, en este orden:

1. La forma de desplegar, porque fija cuántos programas hay.
2. El lenguaje y framework, según lo que sabe el equipo y lo que pide cada programa.
3. La organización del código, que depende de si el framework trae forma y puede cambiar de un módulo a otro: hexagonal solo donde las reglas lo piden.
4. La persistencia, según la forma de los datos y la consistencia.
5. La comunicación, tarea por tarea: directa de base, cola solo en la tarea que muestra su señal, CQRS solo en la parte que lo justifica.
6. El alojamiento al final, porque depende de lo ya elegido:
   - Una tarea que puede ser larga no va en una función con duración máxima.
   - Un proceso continuo (trabajador de una cola) va en contenedores o en un servidor; en otra plataforma, solo tras confirmar en su ficha qué está en beta.
   - Una conexión en vivo dentro de una función se corta y hay que reconectar.
   - SQLite pide un disco que permanezca: en una plataforma de contenedores hay que añadirle un disco persistente.
   - Funciones que abren muchas conexiones piden un reparto de conexiones delante de PostgreSQL o MySQL.

Ejemplo de combinación: un monolito modular en MVC con Django y PostgreSQL, hexagonal solo en el módulo de cobros y una cola solo para el aviso que hay que reintentar, en una plataforma de contenedores.
