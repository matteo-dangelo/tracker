#!/usr/bin/env bash
# Riporta in questa cartella il sorgente e gli strumenti modificati, prima di registrare le modifiche nel ramo sviluppo.
set -euo pipefail
QUI="$(cd "$(dirname "$0")" && pwd)"
cp /home/claude/diario/index.html "$QUI/sorgente/index.html"
cp /home/claude/diario-test/run2.py "$QUI/prove/"
cp /home/claude/tracker-build/build.py /home/claude/tracker-build/package.json "$QUI/strumenti/"
[ -f /home/claude/tracker-build/package-lock.json ] && cp /home/claude/tracker-build/package-lock.json "$QUI/strumenti/"
cp /home/claude/tracker-build/test_*.py "$QUI/prove/"
echo "Copiato. Ora: git add -A && git commit && git push origin sviluppo"
