#!/usr/bin/env bash
# La web se publica sola con cada push a main (.github/workflows/publicar.yml: compila, comprueba con
# comprobar.py --publicar y la sube a GitHub Pages). Este script la vuelve a publicar sin push y espera al resultado.
# Se ejecuta desde la raíz del repo: bash scripts/publicar.sh
set -euo pipefail
cd "$(dirname "$0")/.."
gh workflow run publicar.yml --ref main
sleep 5
id=$(gh run list --workflow publicar.yml --limit 1 --json databaseId -q '.[0].databaseId')
gh run watch "$id" --exit-status
echo "Publicada la versión $(git rev-parse --short origin/main)."
