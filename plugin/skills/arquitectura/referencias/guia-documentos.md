# Qué va en cada documento

La forma está en `ejemplo/`, una arquitectura completa: títulos, campos y columnas son exactos porque un script los lee. Aquí está lo que el ejemplo no explica.

## General o ficha

Cada cosa se escribe en un solo sitio y los demás la enlazan. Si vale para todo el producto, es general; si solo se entiende dentro de una funcionalidad, va en su ficha.

| Tema | General | Ficha |
|---|---|---|
| Datos | `modelo-de-datos.md`: entidades, estados y reglas que siempre se cumplen | Qué lee y qué cambia |
| Contratos | `contratos.md`: formato de errores, fechas y versiones | Sus endpoints o eventos, con sus errores |
| Seguridad | `seguridad.md`: sesión, permisos, secretos y registros | Los abusos de esta funcionalidad y su control |
| Decisiones | ADR o una línea en el RFC | Los ADR que la afectan, en `adr` |

Usa en todas partes los nombres del modelo de datos. Lo que no aplica dice `No aplica: <razón>`; un producto que no guarda datos lo escribe en `Entidades` y no lleva ERD.

## RFC

- `Restricciones`: las `RES-` del PRD son obligatorias. Las que aparecieron en esta fase llevan `RT-001` en adelante, con su origen.
- `Rendimiento y disponibilidad`: cada `NFR-` del PRD, con cómo se cumple y cómo se mide, con número.
- `Cimientos`: di cómo se cumple cada uno en este producto. Si la frase sirve para cualquier otro, no responde.
- `Cómo crece`: lo primero que se quedaría corto, la medida que lo avisa y el paso siguiente. No se construye ahora.
- `Decisiones`: cada ADR con su enlace. Las menores, en una línea: qué se eligió y por qué, qué se descartó y por qué.
- `Supuestos`: lo que se dedujo sin respaldo en el PRD, la UX o `decisiones.md`, escrito para que la usuaria pueda decir "eso no".

## README

Una página para quien no conoce la tecnología. Se escribe al final: cada fila de su tabla resume un ADR o una línea de `Decisiones` del RFC, y no agrega nada propio.

## Modelo de datos

- Cada dato personal dice cuánto se conserva y qué lo borra, y ese borrado ocurre en alguna ficha.
- Si una entidad cambia de estado, su diagrama va aquí y las fichas lo enlazan.

## Ficha

Las cuatro primeras secciones las valida la usuaria: cuentan lo que se ve, sin tecnología. Con `ux: sin-interfaz`, `pantallas` queda vacío.

`Errores y casos frontera` recorre siempre estos cinco casos y omite los que no aplican:

1. Dato vacío o inválido.
2. Sin permiso.
3. Sin conexión o servicio externo caído.
4. Acción repetida dos veces.
5. Dos personas a la vez.

Si la funcionalidad cobra, envía o borra, agrega qué pasa si se cae a mitad y qué impide que un reintento repita el efecto. `ejemplo/funcionalidades/F-002-enviar-recordatorio/ficha.md` muestra cómo.
