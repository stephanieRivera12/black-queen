# black-queen

Plugin de Claude Code para llevar un producto por fases: PRD, Discovery, UX y arquitectura.

## Requisitos

- Python 3.10 o superior (`python3`, `python`, `python3.1X` o `py`). Solo usa la librería estándar.
- Sin Python el plugin avisa por stderr y no bloquea al agente, pero no valida.

## Instalación

Primero agrega los tres marketplaces de las skills de diseño que usa la fase UX. Sin ellos, la instalación se rechaza:

```
/plugin marketplace add nextlevelbuilder/ui-ux-pro-max-skill
/plugin marketplace add pbakaus/impeccable
/plugin marketplace add Leonxlnx/taste-skill
```

Después agrega este marketplace e instala el plugin. Las tres skills de diseño (`ui-ux-pro-max`, `impeccable` y `taste-skill`) se instalan solas:

```
/plugin marketplace add stephanieRivera12/black-queen
/plugin install black-queen@black-queen
```

- `taste-skill` necesita Node 22 o superior y Chrome. Solo se usa para landings y páginas de marketing.
- Si tienes copias manuales de estas skills en `~/.claude/skills`, bórralas para que no aparezcan dos veces.

Para desarrollar, el plugin también carga directo desde la carpeta (sin instalar las skills de diseño):

```
claude --plugin-dir ./plugin
```

## Uso

Escribe `/black-queen:prd` y responde las preguntas. El redactor no termina hasta que el PRD
valida, con un máximo de 3 intentos; después deja terminar y guarda los errores restantes.

## Discovery

`/black-queen:discovery` (o la propuesta del `prd` en su paso 1) busca en la web datos con fuente y fecha sobre el problema.
Tres investigadores trabajan en paralelo (mercado, quejas y competencia), un verificador los revisa y la usuaria aprueba en una respuesta (`todos`, `1,3,5`, `todos menos 4` o `ninguno`).
Lo aprobado entra a `brief.md` como `B-NNN`; todo lo demás queda en `docs/prd/<nombre>/discovery/discovery.md`.
Antes de buscar, el skill pide permiso mostrando los términos de la categoría, y un hook bloquea toda búsqueda que revele la idea.

El puntero vive en `docs/prd/.discovery-activo.json` y se desactiva al terminar:

```
{"carpeta": "docs/prd/<nombre>/discovery", "activo": false}
```

Cada investigador tiene un contador, `docs/prd/.discovery-activo-<agente>.json`, con `{"fallos": 0, "errores_restantes": []}`.

## UX

`/black-queen:ux` diseña la interfaz antes de construir, a partir de un PRD aprobado, un spec o una tarea.
Pide referencias (imágenes, archivos de diseño, links, Figma o solo hablado); un diseñador escribe, un revisor revisa y la usuaria aprueba primero el sistema de diseño y después el prototipo.
Deja en `docs/ux/<nombre>/` el sistema de diseño (`DESIGN.md`, `tokens.css` y `sistema-de-diseno.html`) y un prototipo HTML que se abre con doble clic en `prototipo/index.html`.
Si una lista va a crecer con el uso, pregunta cómo se ve más (páginas con número, botón "Cargar más" o sola al bajar), lo enseña en el prototipo y lo anota en `entrada.md`, bajo `## Listas que crecen`.
Si un cambio contradice el PRD, muestra las dos versiones y pregunta antes de cambiarlo.

El puntero vive en `docs/ux/.ux-activo.json` y se desactiva al terminar:

```
{"carpeta": "docs/ux/<nombre>", "activo": false, "fase": "prototipo", "fallos": 0, "errores_restantes": []}
```

## Arquitectura

`/black-queen:arquitectura` define cómo se construye el producto, a partir de un PRD aprobado y su UX (si tiene pantallas), un spec o una tarea.
Pregunta una decisión a la vez, con opciones y una recomendación; un arquitecto escribe los documentos, un revisor los revisa y la usuaria aprueba.
Deja en `docs/arquitectura/<nombre>/` un `README.md`, el RFC, los ADR, el modelo de datos, la seguridad, los contratos y una ficha con diagramas por funcionalidad.
También quedan escritos cuántas veces llama cada pantalla al servidor, cómo se piden las listas que crecen, qué riesgos de seguridad aplican, qué corre en segundo plano, cómo se mide cada KPI, qué parte del código puede usar a cuál, qué se hace si algo falla y cuánto cuesta al mes. Una arquitectura aprobada antes de estas reglas sigue siendo válida: solo avisa.
También sirve para retomar la fase o cambiar algo ya decidido: antes de tocar nada, muestra qué documentos hay que repasar.

El puntero vive en `docs/arquitectura/.arquitectura-activo.json` y se desactiva al terminar:

```
{"carpeta": "docs/arquitectura/<nombre>", "activo": false, "fase": "general", "fallos": 0, "errores_restantes": []}
```

## Tiempo límite

El hook de cada puerta tiene un tiempo límite de 30 segundos (`timeout` en `hooks/hooks.json`).

## Estado

El estado de la puerta vive en `docs/prd/.prd-activo.json`:

```
{"ruta_prd": "docs/prd/<nombre>/prd.md", "fallos": 0, "errores_restantes": []}
```

## Evals

Los casos viven en `evals/` (uno por carpeta, con `prompt.md` y `graders/`) y los de regresión en `evals/regresiones/`.
Cuestan dinero y necesitan red, así que se corren a mano antes de publicar una versión.
Cada corrida cuesta entre 0,1 y 3,6 USD según el caso (medido en diciembre de 2026); `--runs 1` y `--ablation none` evitan repetirlo 3 veces y correrlo además sin el plugin.
Se corre un caso a la vez. Este comando vale para los del PRD, incluidos los `uso-*`; los demás necesitan lo que se dice debajo:

```
claude plugin eval plugin --case <nombre> --runs 1 --ablation none --threshold 0.8 --max-cost-usd 4 --allow-tools Write Edit --judge-model sonnet
```

`Write` y `Edit` son herramientas protegidas y hay que concederlas con `--allow-tools`; `Agent` no está en esa lista, así que no necesita permiso.
Los casos `ux-*` necesitan además `Bash` y `Skill` en `--allow-tools`, y los `ux-lista-*` también `--scaffold`; los de Discovery que buscan en la web, `WebSearch`, `WebFetch` y `Bash`.
Los casos `arq-*` necesitan `--scaffold`, que corre el `preparar.sh` de cada caso (fuera del sandbox) para dejar listos sus archivos, y `Bash` y `Skill` en `--allow-tools`:

```
claude plugin eval plugin --case <nombre> --scaffold --runs 1 --ablation none --max-cost-usd 4 --allow-tools Write Edit Bash Skill --judge-model sonnet
```

Los graders de contenido leen el archivo exacto que el prompt pide escribir (`source: file`).
