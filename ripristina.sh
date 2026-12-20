#!/usr/bin/env bash
# Rimette sorgente, strumenti e prove nelle posizioni che gli script si aspettano (percorsi fissi sotto /home/claude).
set -euo pipefail
QUI="$(cd "$(dirname "$0")" && pwd)"
mkdir -p /home/claude/diario /home/claude/diario-test /home/claude/tracker-build
cp "$QUI/sorgente/index.html" /home/claude/diario/index.html
cp "$QUI/prove/run2.py" /home/claude/diario-test/
cp "$QUI/strumenti/build.py" "$QUI/strumenti/package.json" "$QUI/strumenti/invito.json" "$QUI/strumenti/invito.py" /home/claude/tracker-build/
[ -f "$QUI/strumenti/package-lock.json" ] && cp "$QUI/strumenti/package-lock.json" /home/claude/tracker-build/
cp "$QUI"/prove/test_*.py /home/claude/tracker-build/
cp "$QUI/prove/dati_inventati.js" "$QUI/strumenti/prova.sh" /home/claude/tracker-build/
(cd /home/claude/tracker-build && npm install --no-audit --no-fund)
python3 -c "import playwright" 2>/dev/null || pip install --break-system-packages playwright
echo "Pronto. Sorgente di lavoro: /home/claude/diario/index.html"
