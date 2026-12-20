#!/usr/bin/env bash
# Costruisce il pacchetto, avvia i due server locali (sorgente 8765, pacchetto 8766), esegue le prove indicate e li ferma.
# uso: bash prova.sh [tutte | invito run2 import import-pkg pc pc-pkg stili stili-pkg dist update passaggio]...
set -uo pipefail
cd /home/claude
SRC_DIR="${TRK_SRC_DIR:-/home/claude/diario}"; APP_DIR="${TRK_APP_DIR:-/home/claude/tracker-app}"; export TRK_SRC="$SRC_DIR/index.html"   # altre cartelle: per provare ciò che si sta per pubblicare
python3 -m http.server 8765 --bind 127.0.0.1 --directory "$SRC_DIR" >/dev/null 2>&1 & S1=$!
(cd /home/claude/tracker-build && python3 build.py "$SRC_DIR/index.html" "$APP_DIR" | sed -n 1p)
python3 -m http.server 8766 --bind 127.0.0.1 --directory "$APP_DIR" >/dev/null 2>&1 & S2=$!
trap 'kill $S1 $S2 2>/dev/null' EXIT
sleep 1; RC=0; T=/home/claude/tracker-build
run() { name=$1; shift; ( "$@" ) > /tmp/prova-$name.log 2>&1; r=$?; echo "$name: exit $r | ok $(grep -c '^ok ' /tmp/prova-$name.log) | FAIL $(grep -c '^FAIL' /tmp/prova-$name.log)"; grep -E '^FAIL|Traceback|Error:|TimeoutError' /tmp/prova-$name.log | head -12; [ $r -ne 0 ] && RC=1; }
LIST="${*:-tutte}"; [ "$LIST" = tutte ] && LIST="invito run2 import import-pkg pc pc-pkg stili stili-pkg dist update passaggio"
for t in $LIST; do
  case "$t" in
    invito)     run invito bash -c "cd $T && timeout 300 python3 test_invito.py" ;;
    run2)       run run2 bash -c 'cd /home/claude/diario-test && timeout 500 python3 run2.py' ;;
    import)     run import-sorgente bash -c "cd $T && timeout 500 python3 test_import.py" ;;
    import-pkg) run import-pacchetto bash -c "cd $T && timeout 500 python3 test_import.py http://localhost:8766/" ;;
    pc)         run computer-sorgente bash -c "cd $T && timeout 500 python3 test_pc.py" ;;
    pc-pkg)     run computer-pacchetto bash -c "cd $T && timeout 500 python3 test_pc.py http://localhost:8766/" ;;
    stili)      run stili-sorgente bash -c "cd $T && timeout 560 python3 test_stili.py" ;;
    stili-pkg)  run stili-pacchetto bash -c "cd $T && timeout 560 python3 test_stili.py http://localhost:8766/index.html" ;;
    dist)       run pacchetto bash -c "cd $T && timeout 300 python3 test_dist.py" ;;
    update)     run aggiornamento bash -c "cd $T && timeout 400 python3 test_update.py" ;;
    passaggio)  run passaggio bash -c "cd $T && timeout 300 python3 test_passaggio.py $APP_DIR" ;;
  esac
done
exit $RC
