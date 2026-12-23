---
estado: aprobado
fecha: 2026-12-09
---

# Taller Los Olivos

Sistema de diseño de un taller de aceite de oliva con tienda pequeña. Cálido y sobrio: verdes de olivo sobre un fondo crema, con acentos de barro. Este archivo es el ejemplo del formato; la marca es ficticia.

## Tokens — Colors

| Name | Value | Token | Role |
|---|---|---|---|
| primary | #5B6B2F | --color-primary | Acciones principales y enlaces |
| primary-active | #46531F | --color-primary-active | Botón primario al pulsar o pasar el cursor |
| primary-disabled | #C9CFB5 | --color-primary-disabled | Botón primario deshabilitado |
| secondary | #8C5A2B | --color-secondary | Acciones secundarias y acentos de barro |
| ink | #26301A | --color-ink | Títulos y texto de mayor jerarquía |
| body | #4A5240 | --color-body | Texto corrido |
| muted | #6B7360 | --color-muted | Texto de apoyo y ayudas |
| hairline | #D9DCCB | --color-hairline | Bordes finos y separadores |
| canvas | #FBF8F0 | --color-canvas | Fondo de las páginas |
| surface | #FFFFFF | --color-surface | Tarjetas, campos y modales |
| surface-soft | #F1EEDF | --color-surface-soft | Bandas y fondos suaves |
| on-primary | #FFFFFF | --color-on-primary | Texto sobre fondos de color intenso |
| focus | #2F6F9F | --color-focus | Anillo de foco del teclado |
| overlay | rgba(38, 48, 26, 0.5) | --color-overlay | Fondo atenuado detrás de un modal |

## Tokens — Semantic

| Name | Value | Token | Role |
|---|---|---|---|
| success | #2F6B3A | --color-success | Texto e icono: Operación terminada |
| success-bg | #E4F2E6 | --color-success-bg | Fondo: Operación terminada |
| success-border | #9CCBA4 | --color-success-border | Borde: Operación terminada |
| error | #A8322D | --color-error | Texto e icono: Error o acción destructiva |
| error-bg | #FBE9E7 | --color-error-bg | Fondo: Error o acción destructiva |
| error-border | #E3A9A4 | --color-error-border | Borde: Error o acción destructiva |
| warning | #8A5A00 | --color-warning | Texto e icono: Aviso que pide atención |
| warning-bg | #FFF3D6 | --color-warning-bg | Fondo: Aviso que pide atención |
| warning-border | #E8C26B | --color-warning-border | Borde: Aviso que pide atención |
| info | #1F5F7A | --color-info | Texto e icono: Información neutra |
| info-bg | #E3F1F7 | --color-info-bg | Fondo: Información neutra |
| info-border | #9CC7D8 | --color-info-border | Borde: Información neutra |

## Tokens — Typography

### Lora

- **Role:** Títulos y cifras destacadas
- **Weights:** 500, 700
- **Substitute:** Georgia

### Inter

- **Role:** Texto corrido, botones y campos
- **Weights:** 400, 500, 600
- **Substitute:** Arial

### Type Scale

| Role | Size | Line Height | Letter Spacing | Token |
|---|---|---|---|---|
| display-lg | 44px | 52px | -0.5px | --type-display-lg |
| heading-lg | 32px | 40px | -0.25px | --type-heading-lg |
| heading-md | 24px | 32px | 0 | --type-heading-md |
| body-md | 16px | 24px | 0 | --type-body-md |
| body-sm | 14px | 20px | 0 | --type-body-sm |
| caption | 12px | 16px | 0.2px | --type-caption |
| button | 15px | 20px | 0.2px | --type-button |

## Tokens — Spacing & Shapes

### Spacing Scale

| Name | Value | Token | Role |
|---|---|---|---|
| xs | 4px | --space-xs | Separación mínima entre icono y texto |
| sm | 8px | --space-sm | Relleno vertical de botones |
| md | 16px | --space-md | Relleno de campos y alertas |
| lg | 24px | --space-lg | Relleno de tarjetas y botones |
| xl | 32px | --space-xl | Relleno de modales |
| xxl | 48px | --space-xxl | Separación entre secciones |

### Border Radius

| Name | Value | Token | Role |
|---|---|---|---|
| sm | 4px | --radius-sm | Botones y campos |
| md | 8px | --radius-md | Tarjetas, alertas y toasts |
| lg | 16px | --radius-lg | Modales |
| pill | 999px | --radius-pill | Etiquetas redondeadas |

## Tokens — Elevation & Motion

### Elevation

| Name | Value | Token | Role |
|---|---|---|---|
| sm | 0 1px 2px rgba(38, 48, 26, 0.12) | --shadow-sm | Tarjetas en reposo |
| md | 0 4px 12px rgba(38, 48, 26, 0.16) | --shadow-md | Toasts y menús |
| lg | 0 12px 32px rgba(38, 48, 26, 0.24) | --shadow-lg | Modales |

### Motion

| Name | Value | Token | Role |
|---|---|---|---|
| duration-fast | 120ms | --motion-duration-fast | Cambios de estado de un botón |
| duration-base | 200ms | --motion-duration-base | Apertura de modales y toasts |
| duration-slow | 320ms | --motion-duration-slow | Transiciones entre pantallas |
| easing-standard | cubic-bezier(0.2, 0, 0, 1) | --motion-easing-standard | Curva de todas las animaciones |

## Components

### button primary

- **backgroundColor:** `{colors.primary}`
- **textColor:** `{colors.on-primary}`
- **typography:** `{typography.button}`
- **rounded:** `{rounded.sm}`
- **padding:** `{spacing.sm} {spacing.lg}`
- **transition:** `{motion.duration-fast} {motion.easing-standard}`

### button secondary

- **backgroundColor:** `{colors.secondary}`
- **textColor:** `{colors.on-primary}`
- **typography:** `{typography.button}`
- **rounded:** `{rounded.sm}`
- **padding:** `{spacing.sm} {spacing.lg}`
- **transition:** `{motion.duration-fast} {motion.easing-standard}`

### button tertiary

- **backgroundColor:** `{colors.canvas}`
- **textColor:** `{colors.primary}`
- **typography:** `{typography.button}`
- **rounded:** `{rounded.sm}`
- **padding:** `{spacing.sm} {spacing.lg}`
- **border:** `1px solid {colors.hairline}`
- **transition:** `{motion.duration-fast} {motion.easing-standard}`

### button success

- **backgroundColor:** `{colors.success}`
- **textColor:** `{colors.on-primary}`
- **typography:** `{typography.button}`
- **rounded:** `{rounded.sm}`
- **padding:** `{spacing.sm} {spacing.lg}`
- **transition:** `{motion.duration-fast} {motion.easing-standard}`

### button danger

- **backgroundColor:** `{colors.error}`
- **textColor:** `{colors.on-primary}`
- **typography:** `{typography.button}`
- **rounded:** `{rounded.sm}`
- **padding:** `{spacing.sm} {spacing.lg}`
- **transition:** `{motion.duration-fast} {motion.easing-standard}`

### text input

- **backgroundColor:** `{colors.surface}`
- **textColor:** `{colors.ink}`
- **typography:** `{typography.body-md}`
- **rounded:** `{rounded.sm}`
- **padding:** `{spacing.sm} {spacing.md}`
- **border:** `1px solid {colors.hairline}`
- **helperTextColor:** `{colors.muted}`
- **errorTextColor:** `{colors.error}`

### modal

- **backgroundColor:** `{colors.surface}`
- **textColor:** `{colors.body}`
- **backdropColor:** `{colors.overlay}`
- **rounded:** `{rounded.lg}`
- **padding:** `{spacing.xl}`
- **shadow:** `{elevation.lg}`
- **transition:** `{motion.duration-base} {motion.easing-standard}`

### toast

- **backgroundColor:** `{colors.ink}`
- **textColor:** `{colors.on-primary}`
- **typography:** `{typography.body-sm}`
- **rounded:** `{rounded.md}`
- **padding:** `{spacing.md}`
- **shadow:** `{elevation.md}`
- **transition:** `{motion.duration-base} {motion.easing-standard}`

### alert inline

- **backgroundColor:** `{colors.info-bg}`
- **textColor:** `{colors.info}`
- **border:** `1px solid {colors.info-border}`
- **typography:** `{typography.body-md}`
- **rounded:** `{rounded.md}`
- **padding:** `{spacing.md}`

### card

- **backgroundColor:** `{colors.surface}`
- **textColor:** `{colors.body}`
- **border:** `1px solid {colors.hairline}`
- **rounded:** `{rounded.md}`
- **padding:** `{spacing.lg}`
- **shadow:** `{elevation.sm}`

## Do's and Don'ts

- Usa el verde de olivo solo para la acción principal de cada pantalla.
- Usa siempre los tokens de este archivo; no escribas colores ni tamaños sueltos.
- Muestra un estado vacío y uno de carga en cada pantalla que lista datos.
- No pongas dos botones primarios en la misma vista.
- No uses el color como única señal: acompaña los errores con texto.

## Layout

Rejilla de 12 columnas en escritorio y una sola columna en móvil. El contenido no pasa de `--container-max`.

| Name | Value | Token | Role |
|---|---|---|---|
| breakpoint-mobile | 640px | --bp-mobile | Por debajo, una sola columna |
| breakpoint-desktop | 1024px | --bp-desktop | Desde aquí, rejilla de 12 columnas |
| container-max | 1120px | --container-max | Ancho máximo del contenido |

## States

| Component | State | Changes |
|---|---|---|
| button primary | normal | Fondo y texto base, sin sombra |
| button primary | hover | Fondo un paso más oscuro |
| button primary | active | Fondo del estado pulsado, sin sombra |
| button primary | focus | Anillo de foco de 2px con {colors.focus} |
| button primary | disabled | Fondo apagado, sin cursor de acción |
| button secondary | normal | Fondo y texto base, sin sombra |
| button secondary | hover | Fondo un paso más oscuro |
| button secondary | active | Fondo del estado pulsado, sin sombra |
| button secondary | focus | Anillo de foco de 2px con {colors.focus} |
| button secondary | disabled | Fondo apagado, sin cursor de acción |
| button tertiary | normal | Fondo y texto base, sin sombra |
| button tertiary | hover | Fondo un paso más oscuro |
| button tertiary | active | Fondo del estado pulsado, sin sombra |
| button tertiary | focus | Anillo de foco de 2px con {colors.focus} |
| button tertiary | disabled | Fondo apagado, sin cursor de acción |
| button success | normal | Fondo y texto base, sin sombra |
| button success | hover | Fondo un paso más oscuro |
| button success | active | Fondo del estado pulsado, sin sombra |
| button success | focus | Anillo de foco de 2px con {colors.focus} |
| button success | disabled | Fondo apagado, sin cursor de acción |
| button danger | normal | Fondo y texto base, sin sombra |
| button danger | hover | Fondo un paso más oscuro |
| button danger | active | Fondo del estado pulsado, sin sombra |
| button danger | focus | Anillo de foco de 2px con {colors.focus} |
| button danger | disabled | Fondo apagado, sin cursor de acción |
| text input | focus | Borde y anillo con {colors.focus} |
| text input | error | Borde con {colors.error} y mensaje de error debajo |
| text input | disabled | Fondo {colors.surface-soft} y texto {colors.muted} |
| screen | empty | Ilustración sencilla, una frase que explica qué falta y un botón primario |
| screen | loading | Bloques con el color {colors.hairline} que ocupan el lugar del contenido |
