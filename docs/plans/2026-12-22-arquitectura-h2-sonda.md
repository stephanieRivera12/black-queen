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
