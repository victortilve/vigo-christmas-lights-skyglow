#!/usr/bin/env bash
# Build the Word version for Lighting Research & Technology (1.5 line spacing, Sage Vancouver).
set -euo pipefail
cd "$(dirname "$0")"
pandoc manuscript_lrt.md --citeproc --resource-path=.:../.. \
  --reference-doc=reference_lrt.docx -o Tilve_LRT_LPTMM2026_Vigo_Christmas_lights.docx
echo "-> paper/lrt/Tilve_LRT_LPTMM2026_Vigo_Christmas_lights.docx"
