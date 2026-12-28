# Preparación compartida de los casos arq-* y ux-lista-*. Lo carga el preparar.sh de cada caso y corre en el
# espacio de trabajo vacío de la corrida, solo con `claude plugin eval --scaffold`.
# Si este archivo no encuentra el plugin, el guion falla antes de gastar un turno.

COMUN="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS="$(cd "$COMUN/../../skills" && pwd)"
EJEMPLO_PRD="$SKILLS/prd/referencias/ejemplo-prd.md"
EJEMPLO_UX="$SKILLS/ux/referencias/ejemplos"
EJEMPLO_ARQ="$SKILLS/arquitectura/referencias/ejemplo"

# sustituir <archivo> <expresión de sed>: igual en macOS y Linux, y falla si no cambió nada.
sustituir() {
  sed "$2" "$1" > "$1.nuevo"
  if cmp -s "$1" "$1.nuevo"; then echo "sin cambios en $1: $2" >&2; return 1; fi
  mv "$1.nuevo" "$1"
}

# prd <nombre> [archivo de origen]: deja el PRD en docs/prd/<nombre>/prd.md.
prd() {
  mkdir -p "docs/prd/$1"
  cp "${2:-$COMUN/$1/prd.md}" "docs/prd/$1/prd.md"
}

prd_del_taller() {
  prd taller "$EJEMPLO_PRD"
  sustituir docs/prd/taller/prd.md 's/^estado: borrador$/estado: aprobado/'
}

ux_del_taller() {
  mkdir -p docs/ux
  cp -R "$EJEMPLO_UX" docs/ux/taller
}

# ux_minima <nombre> <IDs que cubre>: sistema de diseño del ejemplo y una sola pantalla.
ux_minima() {
  local carpeta="docs/ux/$1"
  mkdir -p "$carpeta/prototipo"
  cp "$EJEMPLO_UX/DESIGN.md" "$EJEMPLO_UX/tokens.css" "$carpeta/"
  # El catálogo del ejemplo enlaza el mapa de pantallas, que aquí también existe.
  cp "$EJEMPLO_UX/sistema-de-diseno.html" "$carpeta/"
  printf -- '---\ntipo: prd\nfuente: docs/prd/%s/prd.md\nproyecto: nuevo\nfecha: 2026-12-22\n---\n' "$1" > "$carpeta/entrada.md"
  pagina "$carpeta/prototipo/index.html" "" '<a href="inicio.html">Abrir la pantalla principal</a>'
  pagina "$carpeta/prototipo/inicio.html" " data-cubre=\"$2\"" '<a href="index.html">Mapa de pantallas</a>'
}

pagina() {
  cat > "$1" <<HTML
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Prototipo</title>
  <link rel="stylesheet" href="../tokens.css">
</head>
<body$2>
  <main>
    <h1>Pantalla principal</h1>
    $3
  </main>
</body>
</html>
HTML
}

# arquitectura_del_taller: el ejemplo completo del skill, con su PRD aprobado y su UX.
arquitectura_del_taller() {
  prd_del_taller
  ux_del_taller
  mkdir -p docs/arquitectura
  cp -R "$EJEMPLO_ARQ" docs/arquitectura/taller
}

# entrada_prd <nombre> <ux> <proyecto> : cabecera de entrada.md; lo demás se añade por la entrada estándar.
entrada_prd() {
  mkdir -p "docs/arquitectura/$1"
  {
    printf -- '---\ntipo: prd\nfuente: docs/prd/%s/prd.md\nversion_prd: 1\nux: %s\nproyecto: %s\nfecha: 2026-12-22\n---\n\n' "$1" "$2" "$3"
    cat
  } > "docs/arquitectura/$1/entrada.md"
}

# ux_sistema_aprobado <nombre>: sistema de diseño ya aprobado, sin prototipo; el pedido llega por la entrada estándar.
ux_sistema_aprobado() {
  local carpeta="docs/ux/$1"
  mkdir -p "$carpeta"
  cp "$EJEMPLO_UX/DESIGN.md" "$EJEMPLO_UX/tokens.css" "$EJEMPLO_UX/sistema-de-diseno.html" "$carpeta/"
  # `aprobado` es de la UX completa y llega en el último paso; aquí solo gustó el sistema.
  sustituir "$carpeta/DESIGN.md" 's/^estado: aprobado$/estado: borrador/'
  {
    printf -- '---\ntipo: spec\nproyecto: nuevo\nfecha: 2026-12-28\n---\n\n'
    cat
  } > "$carpeta/entrada.md"
}
