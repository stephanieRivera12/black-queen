# Diagramas

Se escriben en Mermaid dentro del documento. Cada uno cuenta una sola cosa, con los nombres del modelo de datos, y dice lo mismo que el texto.

| Diagrama | Tipo, escrito así | Dónde | Cuándo |
|---|---|---|---|
| Arquitectura general | `flowchart` | `README.md` | Siempre |
| Modelo de datos | `erDiagram` | `modelo-de-datos.md` | Si se guardan datos |
| Flujo | `flowchart` | Ficha | Siempre, con sus errores |
| Secuencia | `sequenceDiagram` | Ficha | Si intervienen dos o más componentes o servicios |
| Estados | `stateDiagram-v2` | `modelo-de-datos.md`; las fichas lo enlazan | Si una entidad cambia de estado |

Un componente es un proceso propio o un servicio externo. La base de datos cuenta como parte del proceso que la usa, y la pantalla, como parte de la web: guardar un formulario es un solo componente y no lleva secuencia. Una aplicación instalada cuenta aparte.

## Para que se lea

- Usa `flowchart TD` si hay más de cuatro nodos seguidos: `LR` los encoge hasta que no se leen.
- Al pasar de unos 15 nodos, divide: uno por cada camino.
- Deja los colores por defecto, que funcionan en modo claro y oscuro.

## Para que GitHub lo dibuje

- El bloque empieza en la primera columna, fuera de viñetas y citas.
- Un diagrama es solo formas clásicas (`a["texto"]`, `a{"texto"}`, `a[("texto")]`), flechas y texto. El validador rechaza `@{`, `click`, `link`, `url(`, `%%{` y el HTML, salvo `<br/>`. Los enlaces y las imágenes van fuera, en el documento.
- Una variable se escribe `{id}`, no entre ángulos.
- Los identificadores son una palabra sin tildes y distinta de `end`; el nombre visible va entre comillas.
- Deja un espacio a cada lado de la flecha: `a---orden` dibuja un círculo y pierde la "o".
- En una secuencia, el mensaje va sin `;`, que lo corta.
- En un `erDiagram`, cada relación lleva `: verbo` y cada campo, `tipo nombre`. Una entidad con espacios o tildes va entre comillas, escrita igual que su título.

## Un mínimo de cada uno

Arquitectura general, con grupos:

```mermaid
flowchart TD
  persona["Cliente"] --> web
  subgraph app["Aplicación"]
    web["Web"]
  end
  web --> datos[("Base de datos")]
```

Flujo, con sus errores:

```mermaid
flowchart TD
  pide["Pide una cita"] --> libre{"¿Sigue libre?"}
  libre -- "no" --> otra["Ofrece otra hora"]
  libre -- "sí" --> guarda["Guarda la cita"]
```

Modelo de datos:

```mermaid
erDiagram
  Cliente ||--o{ Cita : pide
  Cliente {
    uuid id
    string nombre
  }
  Cita {
    uuid id
    string estado
  }
```

Secuencia, con lo que pasa si algo falla:

```mermaid
sequenceDiagram
  participant Web as Web
  participant Correo as Servicio de correo
  Web->>Correo: pide el aviso
  alt lo acepta
    Correo-->>Web: identificador
  else no responde
    Web->>Web: lo deja pendiente
  end
```

Estados:

```mermaid
stateDiagram-v2
  [*] --> pendiente
  pendiente --> confirmada : el taller acepta
  pendiente --> cancelada : el cliente cancela
  confirmada --> [*]
  cancelada --> [*]
```
