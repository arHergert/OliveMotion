#!/usr/bin/env bash
# fuer Git Bash (Claude Code unter Windows), Linux und macOS
cd "$(dirname "$0")" || exit 1
for p in .venv/bin/python .venv/Scripts/python.exe; do [ -x "$p" ] && exec "$p" -m motion "$@"; done
echo "Bitte zuerst die Einrichtung ausfuehren: setup.bat (Windows) oder bash setup.sh (macOS, Linux)"; exit 1
