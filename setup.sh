#!/usr/bin/env bash
# Einrichtung fuer macOS und Linux:  bash setup.sh
cd "$(dirname "$0")" || exit 1
PY=""
for p in python3.13 python3.12 python3.11 python3.10 python3 python; do
  if "$p" -c 'import sys; sys.exit(0 if (3,10)<=sys.version_info[:2]<=(3,13) and sys.maxsize>2**32 else 1)' >/dev/null 2>&1; then PY="$p"; break; fi
done
if [ -z "$PY" ]; then
  echo "Kein passendes Python gefunden (3.10 bis 3.13)."
  echo "Installieren: brew install python@3.12   oder das Installationspaket von python.org"
  echo "Danach ein neues Terminal oeffnen und noch einmal: bash setup.sh"
  exit 1
fi
echo "Verwende $PY ($("$PY" --version 2>&1))"
finde() { V=""; for p in .venv/bin/python .venv/Scripts/python.exe; do if "$p" -c 'import sys' >/dev/null 2>&1; then V="$p"; break; fi; done; }
finde
if [ -z "$V" ]; then
  if [ -d .venv ]; then echo "Vorhandene .venv passt nicht zu diesem Rechner, lege sie neu an"; rm -rf .venv; fi
  "$PY" -m venv .venv; finde
fi
[ -n "$V" ] || { echo "Einrichtung fehlgeschlagen, Meldung oben lesen."; exit 1; }
"$V" -m pip install --upgrade pip -q
"$V" -m pip install -r requirements.txt || { echo "Einrichtung fehlgeschlagen, Meldung oben lesen."; exit 1; }
"$V" -m motion doctor
