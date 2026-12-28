# Listas que crecen

Una lista que se acumula con el uso no cabe entera en una pantalla. Cómo se pide más se decide aquí, con la usuaria, y no durante la construcción.

## 1. Cuál crece

- **Crece** la lista que suma elementos cuando la gente usa el producto: pedidos, clientes, mensajes, productos, comentarios. Míralo en las historias y requisitos (o los `T-`), y en el "Uso esperado" del PRD (un `NFR-` o un `SUP-`), que dice cuánto se guarda.
- **No crece** la que tiene un número fijo o que solo cambia quien construye el producto: los días de la semana, los estados de un pedido, las opciones de un menú. No se pregunta por ella ni lleva nada de esta guía.
- Si dudas, piensa en un año de uso normal: si puede pasar de lo que cabe en dos pantallas de celular, crece.

Tú propones cuáles crecen y la usuaria lo confirma en la misma pregunta. Si ninguna crece, no preguntas nada: se lo dices en una línea.

## 2. La pregunta

Una sola vez, con todas las listas en un mismo mensaje, en lenguaje llano y con una recomendada por lista:

> **<Lista>** irá creciendo con <qué la hace crecer>. ¿Cómo quieres ver más?
> A) Un botón "Cargar más" al final: sigues donde estás y ves más cuando quieras.
> B) Páginas con número: 1, 2, 3… Puedes volver a una página exacta.
> C) Se carga sola al bajar: no pulsas nada mientras miras.
> D) No lo sé todavía: uso la recomendada y la ves en el prototipo.
>
> Las demás listas no crecen, así que se muestran completas: <cuáles>.

| Forma | Cuándo se recomienda |
|---|---|
| `cargar-mas` | Explorar un catálogo o mirar lo más reciente. Es la opción habitual |
| `paginas` | Buscar, comparar o administrar; hay que volver a un punto exacto |
| `automatico` | Contenido que se mira sin buscar algo concreto; nunca si tapa el pie de página |

- Marca "(recomendada)" en la que toca según la tabla y di por qué en una línea, con lo que contó ella. En un proyecto existente, recomienda la que ya usa.
- Nada se anota como elegido por ella si no se le mostró. La forma sale de su respuesta, nunca de una referencia ni de otro archivo.
- Si ya delegó las decisiones o aprobó por adelantado, usa la recomendada sin esperar y díselo.
- Si contestó "No lo sé" o delegó, `Por qué` empieza así: `recomendada, ella no eligió: <motivo>`.

## 3. Dónde queda escrito

En `entrada.md`, bajo `## Listas que crecen`, con esta tabla exacta:

```markdown
## Listas que crecen

| ID | Lista | Pantalla | Crece con | Forma | Por qué |
|---|---|---|---|---|---|
| L-001 | Pedidos | pedidos.html | cada pedido; NFR-004 espera 300 al mes | cargar-mas | se mira primero lo más reciente |
```

- `ID`: `L-001`, `L-002`… Uno que se quita no se reutiliza.
- `Pantalla`: el archivo de `prototipo/` donde está la lista. Tú le pones el nombre y el diseñador lo usa.
- `Crece con`: qué la hace crecer y cuánto en una sola lista, no en todo el producto. Si 50 negocios suman 2.000 pedidos al mes y cada uno ve los suyos, son 40.
- `Forma`: `cargar-mas`, `paginas` o `automatico`.
- Si ninguna crece, en lugar de la tabla va una línea: `Ninguna: <por qué>`. Pon el motivo real.
- Lo que va en un comentario o en un bloque de código no cuenta.
- Una UX sin aprobar no pasa el validador sin esta sección.

La elección queda aprobada cuando la usuaria aprueba el prototipo. Las fases siguientes la leen de esta tabla. El tamaño de cada grupo, el orden y los filtros del servidor no van aquí: los decide la arquitectura.

## 4. Cómo se ve en el prototipo

Sin scripts, la lista no puede cambiar sola: cada momento se enseña quieto, uno debajo de otro, en su pantalla o en otra enlazada. Un título llano dice qué momento es, y una frase aclara que esa parte solo existe en el prototipo.

| Momento (`data-estado`) | Qué se ve |
|---|---|
| `cargando` | La primera carga: huecos con la forma de los elementos |
| `cargando-mas` | Lo ya cargado sigue visible y debajo, huecos para lo que llega. Con páginas, los huecos ocupan el lugar de la página que se pide |
| `vacio` | Qué falta y qué puede hacer la persona |
| `fallo` | Lo ya cargado sigue visible, un aviso y "Reintentar", que pide solo el grupo que falló |
| `fin` | El final de la lista: se dice que no hay más y ya no se ofrece pedir más |

El validador reconoce cada pieza por sus marcas. Las dos van en el mismo elemento:

- Cada momento: `data-lista="L-001" data-estado="fallo"`.
- El control para pedir más, en la pantalla de la tabla: `data-lista="L-001" data-control="cargar-mas"`, con la misma palabra que `Forma`. Con `paginas` va en el `<nav>`; con las otras dos, en un enlace o botón.
- El de reintentar: `data-lista="L-001" data-control="reintentar"`, en un enlace o botón.

Nada de esto lleva `hidden`: lo oculto no cuenta.

Además, en toda lista que crece:

- **Volver:** el enlace de regreso del detalle apunta al elemento del que se salió (`pedidos.html#pedido-12`). Si la lista tiene filtros, se ven puestos al volver. Una frase junto a los momentos lo cuenta, porque el prototipo no lo puede hacer solo.
- **Teclado y lector de pantalla:** todo se alcanza con el teclado y el foco se ve. La lista tiene título. Con `cargar-mas` y `paginas` es una lista de verdad (`<ul>`, `<ol>` o `<table>`); con `automatico` va el patrón `feed` de W3C: un contenedor con `role="feed"` y cada elemento en un `<article>`. Lo que se anuncia lleva `role="status"` y el fallo, `role="alert"`. Los huecos llevan `aria-hidden="true"`.
- **Páginas:** `<nav>` con `aria-label` y la página actual con `aria-current="page"`.
- **Automático:** hay también un botón "Cargar más" para quien no baja con el dedo o el ratón, y la carga sola se detiene tras unos grupos para poder llegar al pie.
- **Pie de página:** toda pantalla con una lista que crece deja llegar al pie.
- **Espacio reservado:** cada hueco mide lo mismo que el elemento que llega y las imágenes tienen medidas, para que nada salte.

Fuentes: [NN/g, consejos sobre desplazamiento infinito](https://www.nngroup.com/articles/infinite-scrolling-tips/) · [W3C, patrón feed](https://www.w3.org/WAI/ARIA/apg/patterns/feed/).
