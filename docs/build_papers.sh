#!/bin/bash
# Compilador de papers: Pandoc + paper_styles.css + metadata YAML + WeasyPrint.
# Ejecutable desde la raíz del release o desde docs/.
set -euo pipefail
cd "$(dirname "$0")/.."   # raíz del release

# Ocultar bloque de título visual predeterminado de Pandoc (el título va en el cuerpo)
if ! grep -q "#title-block-header" docs/paper_styles.css; then
  printf '\n#title-block-header, .title-block-header {\n    display: none !important;\n}\n' >> docs/paper_styles.css
fi

build() {
  local md="$1" meta="$2" html="$3" pdf="$4"
  echo "[INFO] $md + $meta + paper_styles.css -> $html"
  pandoc "docs/$md" --metadata-file="docs/$meta" --css=paper_styles.css -s -f markdown -t html5 -o "docs/$html"
  echo "[INFO] WeasyPrint -> docs/$pdf"
  weasyprint "docs/$html" "docs/$pdf"
  echo "[OK] docs/$pdf"
}

build VOYNICH_PAPER_ANGEL_VALDES.md    metadata_es.yaml paper_es.html VOYNICH_PAPER_ANGEL_VALDES.pdf
build VOYNICH_PAPER_ANGEL_VALDES_EN.md metadata_en.yaml paper_en.html VOYNICH_PAPER_ANGEL_VALDES_EN.pdf

# Inyectar metadatos legales en los PDF (título/autor/keywords corregidos)
if python3 -c "import pypdf" 2>/dev/null; then
  (cd docs && python3 inject_metadata.py)
else
  echo "[AVISO] pypdf no disponible; se omite inject_metadata.py"
fi
echo "Papers regenerados con estilos y metadatos."
