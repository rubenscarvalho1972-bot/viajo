#!/usr/bin/env bash
# Letras do app embutidas no APK (sem depender da internet na estrada).
set -euo pipefail
mkdir -p www/fonts
curl -fsSL --retry 3 -o www/fonts/Inter.ttf "https://github.com/google/fonts/raw/main/ofl/inter/Inter%5Bopsz%2Cwght%5D.ttf"
curl -fsSL --retry 3 -o www/fonts/Oswald.ttf "https://github.com/google/fonts/raw/main/ofl/oswald/Oswald%5Bwght%5D.ttf"
ls -la www/fonts
test "$(stat -c%s www/fonts/Inter.ttf)" -gt 100000
test "$(stat -c%s www/fonts/Oswald.ttf)" -gt 50000
