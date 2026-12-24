# Sonda de la fase de arquitectura (H2)

Plan: `docs/plans/2026-12-22-arquitectura-h2.md`, Tarea 1. Fecha: 2026-12-22.

## 1. Diagramas válidos

### 1.1 Arquitectura general

```mermaid
flowchart LR
  Dueño([Dueño del taller]) --> Web[Aplicación web]
  subgraph Servidor
    Web --> API[Módulo de citas]
    API --> Avisos[Módulo de avisos]
  end
  API --> BD[(Base de datos)]
  Avisos -->|mensaje| Canal[Canal de mensajes]
```

### 1.2 Modelo de datos

```mermaid
erDiagram
  Cliente ||--o{ "Vehículo" : tiene
  "Vehículo" ||--o{ Cita : recibe
  Cliente {
    string id PK
    string nombre
  }
  Cita {
    string id PK
    date fecha
    string estado
  }
```

### 1.3 Flujo con errores

```mermaid
flowchart TD
  A[Elige fecha] --> B{¿La fecha es futura?}
  B -->|No| C[Muestra el motivo<br/>y conserva lo escrito]
  C --> A
  B -->|Sí| D{¿Hay espacio?}
  D -->|No| E[Ofrece la siguiente hora libre]
  D -->|Sí| F([Cita guardada])
```

### 1.4 Secuencia

```mermaid
sequenceDiagram
  actor D as Dueño
  participant W as Aplicación
  participant C as Canal de mensajes
  D->>W: Programa el aviso
  W->>C: Envía el aviso
  alt Se entrega
    C-->>W: Entregado
  else Falla
    C-->>W: Error
    W-->>D: Avisa que no salió
  end
```

### 1.5 Estados

```mermaid
stateDiagram-v2
  [*] --> Programada
  Programada --> Enviada: llega la fecha
  Programada --> Cancelada: el cliente paga
  Enviada --> [*]
  Cancelada --> [*]
```

## 2. Diagramas rotos a propósito

### 2.1 Flecha incompleta

```mermaid
flowchart LR
  A[Inicio] -->
```

### 2.2 `subgraph` sin `end`

```mermaid
flowchart LR
  subgraph Servidor
    A --> B
```

### 2.3 Corchete sin cerrar

```mermaid
flowchart LR
  A[Inicio --> B[Fin]
```

### 2.4 Llave sin cerrar en el modelo de datos

```mermaid
erDiagram
  Cita {
    string id PK
```

### 2.5 `alt` sin `end`

```mermaid
sequenceDiagram
  A->>B: Hola
  alt Responde
    B-->>A: Sí
```

### 2.6 Llave sin cerrar en estados

```mermaid
stateDiagram-v2
  state Activa {
    [*] --> Uno
```

## 3. Resultados

### 3.1 Dibujo en GitHub

- Los cinco diagramas válidos se dibujan y se leen en modo oscuro, con tildes, `"Vehículo"` entre comillas y `<br/>`.
- En modo claro se comprobaron a la vista 1.1 y 1.2, cambiando el tema solo en la pestaña. Los otros tres no se miraron en claro.
- Los controles de GitHub tapan la esquina inferior derecha: en 1.1 cubren parte del último nodo. La guía pide `flowchart TD` cuando hay más de cuatro nodos seguidos.
- No se probó la vista previa de ningún editor.

### 3.2 Diagramas rotos

GitHub rechaza los seis con "Unable to render rich display". Una comprobación simple en Python detecta los seis:

| Caso | Comprobación que entra en `AQG-02` |
|---|---|
| 2.1 | La última línea con contenido del bloque termina en una flecha |
| 2.2 | En `flowchart`, cada `subgraph` tiene su `end` |
| 2.3 | En `flowchart`, `[]`, `()` y `{}` balanceados en cada línea, sin contar el texto entre comillas |
| 2.4 y 2.6 | En `erDiagram` y `stateDiagram-v2`, cada `{` al final de una línea tiene su `}` |
| 2.5 | En `sequenceDiagram`, cada `alt`, `loop`, `opt` y `par` tiene su `end` |

Cuidados para no dar falsos errores: las relaciones de `erDiagram` llevan llaves (`||--o{`) y no cuentan; los mensajes de `sequenceDiagram` pueden llevar paréntesis sueltos.

Límite conocido: cualquier otro error de sintaxis lo busca `revisor-arquitectura`.

### 3.3 Recomendaciones para tres productos

`claude -p` con Sonnet, sin herramientas y con un índice mínimo de señales. Las tres citan señales de su producto y descartan microservicios, colas y caché.

| Producto | Lenguaje y framework | Persistencia | Alojamiento | Costo |
|---|---|---|---|---|
| Revista de recetas | JavaScript con Astro | Sin base de datos | Estático con CDN | 0,015 USD |
| Reservas con pago | TypeScript con Next.js | PostgreSQL con transacciones | Plataforma gestionada | 0,016 USD |
| Archivos nocturnos | Python, sin framework web | Archivos, sin base de datos | Máquina pequeña o tarea en contenedor | 0,015 USD |

### 3.4 Una ficha completa

0,069 USD y 19 segundos, con sus ocho secciones y dos diagramas. No inventó lo que faltaba: terminó con 11 preguntas. Varias no cambian el comportamiento (por ejemplo, si los nombres de las entidades coinciden con otro documento). La guía debe pedir solo las que sí lo cambian, y que el agente lea por su cuenta lo que ya está en los documentos.

Gasto total de la sonda: 0,12 USD.

## 4. Conclusión

Todo pasa, salvo la vista de los diagramas en un editor, que no se probó. El plan sigue sin cambios de enfoque.
