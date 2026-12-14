#!/usr/bin/env bash
# Publica la web: compila, la comprueba como para publicar y sube dist/ a la rama gh-pages, que es la que sirve
# GitHub Pages («Deploy from a branch», gh-pages, /). Se ejecuta desde la raíz del repo: bash scripts/publicar.sh
set -euo pipefail
cd "$(dirname "$0")/.."
npm run build
python scripts/comprobar.py --publicar
origen=$(git remote get-url origin)
version=$(git rev-parse --short HEAD)
tmp=$(mktemp -d)
cp -r dist/. "$tmp"
cd "$tmp"
git init -q -b gh-pages
git add -A
git -c user.name="$(git -C "$OLDPWD" config user.name)" -c user.email="$(git -C "$OLDPWD" config user.email)" commit -q -m "Web publicada desde $version"
git push -q --force "$origen" gh-pages
cd - >/dev/null
rm -rf "$tmp"
echo "Publicada la versión $version en gh-pages."
