# Cómo llenar `DESIGN.md`

El modelo completo y válido está en `ejemplos/DESIGN.md` (el "Taller Los Olivos", una marca ficticia). Copia su forma; aquí solo se explica qué va en cada sección. El validador (`validar_ux.py`) lee este formato, así que los títulos y las columnas tienen que ser exactos.

## Encabezado

Un frontmatter con `estado: borrador | aprobado` y `fecha: AAAA-MM-DD`. Después, `# <Nombre>` y un párrafo breve con la dirección de diseño.

## Tablas de tokens

Todas las tablas de tokens llevan las columnas `| Name | Value | Token | Role |`.

- `Name`: el nombre corto con que lo cita un componente, por ejemplo `primary` en `{colors.primary}`.
- `Value`: el valor CSS. Sin `;`, llaves, `<`, `>`, `\`, `@` ni comentarios.
- `Token`: la variable CSS, en minúsculas y con guiones (`--color-primary`). No se puede repetir en todo el archivo.
- `Role`: para qué sirve, en una frase.

La escala tipográfica es la única con otras columnas: `| Role | Size | Line Height | Letter Spacing | Token |`. Cada fila genera tres variables en `tokens.css`: `<token>-size`, `<token>-line-height` y `<token>-letter-spacing`.

## Secciones (todas con `##`)

1. `## Tokens — Colors`: la paleta. Obligatorios: `primary`, `primary-active`, `primary-disabled`, `secondary`, `ink`, `body`, `muted`, `hairline`, `canvas`, `surface-soft`, `on-primary`. Puedes añadir los que tu producto necesite (superficie, foco, fondo de modal).
2. `## Tokens — Semantic`: `success`, `error`, `warning` e `info`; cada uno con su `-bg` y su `-border` (`success`, `success-bg`, `success-border`...).
3. `## Tokens — Typography`: una subsección `### <Familia>` por cada familia, con `- **Substitute:** <alternativa libre>` (obligatorio), y una subsección `### Type Scale` con la tabla de escala. Los pesos y el rol de la familia van como viñetas `- **Weights:**` y `- **Role:**`.
4. `## Tokens — Spacing & Shapes`: subsecciones `### Spacing Scale` y `### Border Radius`.
5. `## Tokens — Elevation & Motion`: subsecciones `### Elevation` (al menos una sombra) y `### Motion` (`duration-fast`, `duration-base` y `easing-standard`).
6. `## Components`: un `### <nombre>` por componente, con viñetas `- **propiedad:** \`valor\``. Los valores apuntan a tokens con `{grupo.nombre}`. Los grupos son `colors`, `typography` (por el `Role` de la escala), `spacing`, `rounded`, `elevation`, `motion` y `layout`. Una referencia a un token que no existe es un error.
7. `## Do's and Don'ts`: viñetas con lo que se hace y lo que no.
8. `## Layout`: la rejilla en texto y la tabla de puntos de quiebre con `breakpoint-mobile` y `breakpoint-desktop`.
9. `## States`: tabla `| Component | State | Changes |`.

Una tabla de tokens que no esté bajo su subsección (por ejemplo, una tabla directa bajo `## Tokens — Elevation & Motion`) se rechaza.

## Componentes obligatorios

`button primary`, `button secondary`, `button tertiary`, `button success`, `button danger`, `modal`, `toast`, `alert inline` y `text input`. Un componente que no existía en un proyecto con diseño previo se titula `### toast (nuevo)`.

## Estados obligatorios (en `## States`)

- Cada botón: `normal`, `hover`, `active`, `focus` y `disabled`.
- `text input`: `focus`, `error` y `disabled`.
- `screen` (cualquier pantalla): `empty` y `loading`.

## Proyecto existente

Si el repo ya tenía interfaz, `DESIGN.md` parte de lo extraído y se respeta. El validador sigue exigiendo todas las secciones, las tablas bien formadas, las referencias que existen y el `Substitute`, pero no exige los tokens, los componentes ni los estados de la lista completa: solo los que usan las pantallas. Lo nuevo se marca `(nuevo)`.
