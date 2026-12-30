#!/bin/bash
# IMPERIA bauen: übersetzen, prüfen, dist/Imperia.app ablegen.
#   ./build.sh              alles bauen und Komponententests ausführen
#   ./build.sh --modelle    vorher alle 3D-Modelle und das Programmsymbol mit Blender neu erzeugen
#   ./build.sh --e2e        zusätzlich die echte App fernsteuern (Menüs, Partie, Bedienung, Geheimcodes …)
#   ./build.sh --ohne-tests nur bauen
set -euo pipefail
cd "$(dirname "$0")"
MODELLE=0; E2E=0; TESTS=1
for a in "$@"; do case "$a" in --modelle) MODELLE=1;; --e2e) E2E=1;; --ohne-tests) TESTS=0;; *) sed -n '2,6p' "$0"; exit 2;; esac; done
fehlt() { echo "Es fehlt: $1"; exit 1; }
command -v cmake >/dev/null || fehlt "CMake (brew install cmake)"
xcrun --find clang++ >/dev/null 2>&1 || fehlt "Xcode-Befehlszeilenwerkzeuge (xcode-select --install)"
mkdir -p build/tmp; export TMPDIR="$PWD/build/tmp"
if [ $MODELLE = 1 ] || [ ! -f assets/models/roman_towncenter.impm ]; then
  B=$(command -v blender || true); [ -n "$B" ] || B=/Applications/Blender.app/Contents/MacOS/Blender; [ -x "$B" ] || fehlt "Blender (blender.org)"
  echo "== Modelle erzeugen"; "$B" -b --factory-startup -P blender/generate.py 2>&1 | grep -E "Modelle in|Error|Traceback" || true
  "$B" -b --factory-startup -P blender/appicon.py -- build/tmp/icon.png >/dev/null 2>&1
  S=build/tmp/Imperia.iconset; rm -rf "$S"; mkdir -p "$S"; for n in 16 32 128 256 512; do sips -z $n $n build/tmp/icon.png --out "$S/icon_${n}x${n}.png" >/dev/null; sips -z $((n*2)) $((n*2)) build/tmp/icon.png --out "$S/icon_${n}x${n}@2x.png" >/dev/null; done
  iconutil -c icns "$S" -o assets/Imperia.icns
fi
echo "== Übersetzen"; cmake -S . -B build/release -DCMAKE_BUILD_TYPE=Release >/dev/null; cmake --build build/release -j "$(sysctl -n hw.ncpu)" | grep -vE "Built target|Building|Linking" || true
cmake --build build/release >/dev/null   # bricht ab, falls oben etwas fehlschlug
if [ $TESTS = 1 ]; then echo "== Komponententests"; tests/lauf.sh; fi
if [ $E2E = 1 ]; then echo "== Spielabläufe"; tests/e2e.sh; fi
rm -rf dist; mkdir -p dist; ditto build/release/Imperia.app dist/Imperia.app; codesign --force --deep -s - dist/Imperia.app 2>/dev/null; codesign --verify --deep dist/Imperia.app
echo "Fertig: $PWD/dist/Imperia.app"
