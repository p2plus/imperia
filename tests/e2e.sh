#!/bin/bash
# Steuert die echte App unsichtbar fern und prüft Zustände. Höchstens vier zugleich, Leistungsmessung nur einzeln: tests/e2e.sh leistung
# BAU=asan tests/e2e.sh nimmt eine Prüffassung aus build/asan (Address Sanitizer), O=ordner trennt gleichzeitige Läufe
# SPRACHE=en tests/e2e.sh spielt alles auf Englisch und schreibt fehlende Übersetzungen nach build/tmp/e2e/*.fehlt
cd "$(dirname "$0")/.."; A=$PWD/build/${BAU:-release}/Imperia.app/Contents/MacOS/Imperia; O=${O:-build/tmp/e2e}; mkdir -p "$O" build/tmp/s; rc=0
caffeinate -d -u -w $$ &   # ohne wachen Bildschirm öffnet macOS kein Fenster, endet mit diesem Skript
sleep 2
L=("$@"); [ $# = 0 ] && for f in tests/e2e/*.txt; do n=$(basename "$f" .txt); [ "$n" != leistung ] && L+=("$n"); done
lauf() { [ -n "$SPRACHE" ] && rm -f "$O/$1.fehlt"; case $1 in mods|ablage) rm -rf "$O/$1.home"; mkdir -p "$O/$1.home/mods"; [ "$1" = mods ] && cp -R tests/mods/ "$O/mods.home/mods/"; [ "$1" = ablage ] && python3 tests/mods_ablage/bombe.py;; esac; IMPERIA_HOME="$PWD/$O/$1.home" "$A" --play "tests/e2e/$1.txt" --hidden --mute ${SPRACHE:+--sprache $SPRACHE --fehlt "$O/$1.fehlt"} > "$O/$1.log" 2>&1; }
for ((i = 0; i < ${#L[@]}; i += 4)); do p=(); for n in "${L[@]:i:4}"; do lauf "$n" & p+=($!); done; k=0; for n in "${L[@]:i:4}"; do if wait "${p[k]}"; then echo "bestanden       $n"; else echo "FEHLGESCHLAGEN  $n"; grep FEHLER "$O/$n.log"; rc=1; fi; k=$((k+1)); done; done
[ "${L[0]}" = leistung ] && grep Bilder "$O/leistung.log"; exit $rc
