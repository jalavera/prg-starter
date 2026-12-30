#!/bin/bash
# Doble clic per obrir PRG Starter a macOS. Busca un Python amb tkinter.
cd "$(dirname "$0")" || exit 1
for p in /usr/local/opt/python@3.13/bin/python3.13 /opt/homebrew/opt/python@3.13/bin/python3.13 python3.13 python3; do
  if command -v "$p" >/dev/null 2>&1 && "$p" -c "import tkinter" >/dev/null 2>&1; then
    exec "$p" prg_starter.py
  fi
done
osascript -e 'display alert "PRG Starter" message "Cal Python amb tkinter: brew install python@3.13 python-tk@3.13"'
