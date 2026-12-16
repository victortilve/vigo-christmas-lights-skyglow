#!/usr/bin/env bash
# PDF of the LRT manuscript (MathML equations, 1.5 spacing) via Pandoc -> HTML -> Chromium.
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
sed -E 's/\\tag\{([0-9]+)\}/\\qquad\\qquad (\1)/g' manuscript_lrt.md > "$tmp/m.md"
pandoc "$tmp/m.md" --citeproc --mathml -s --embed-resources --resource-path=.:../.. \
  --bibliography=../references.bib --csl=../sage-vancouver-lrt.csl \
  --css pdf.css --metadata lang=en -o "$tmp/m.html"
node topdf.js "$tmp/m.html" "$PWD/Tilve_LRT_LPTMM2026_Vigo_Christmas_lights.pdf"
echo "-> paper/lrt/Tilve_LRT_LPTMM2026_Vigo_Christmas_lights.pdf"
