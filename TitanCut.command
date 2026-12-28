#!/bin/bash
# TitanCut en Mac desde el código. Doble clic, o: bash TitanCut.command
cd "$(dirname "$0")" || exit 1
if [ ! -f .venv/listo ]; then
  PY=""
  for v in 3.13 3.12 3.11; do
    for p in "python$v" "/Library/Frameworks/Python.framework/Versions/$v/bin/python3" "/opt/homebrew/bin/python$v"; do
      if [ -z "$PY" ] && "$p" -c "" 2>/dev/null; then PY="$p"; fi
    done
  done
  if [ -z "$PY" ]; then
    echo "Falta Python 3.11, 3.12 o 3.13. Es gratis: https://www.python.org/downloads/"
    exit 1
  fi
  echo "Primera vez: instalando lo necesario. Solo pasa una vez."
  "$PY" -m venv .venv && .venv/bin/python -m pip install --disable-pip-version-check -r requirements.txt && touch .venv/listo || { echo "No se ha podido instalar. Revisa tu conexión."; exit 1; }
fi
exec .venv/bin/python app.py "$@"
