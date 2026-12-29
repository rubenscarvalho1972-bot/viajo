#!/bin/sh
# Prepara o ambiente dos testes locais (29/12/2026): os testes antigos usam caminhos fixos.
# Uso: sh tests/local/preparar.sh   (a partir de qualquer pasta)
R=$(cd "$(dirname "$0")/../.." && pwd)
[ -e /home/claude/viajo-repo ] || ln -s "$R" /home/claude/viajo-repo
[ -e /home/claude/app ] || ln -s "$R/www" /home/claude/app
python3 "$R/tests/local/mktest.py"
echo "ok: repo=$R"
