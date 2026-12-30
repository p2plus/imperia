#!/bin/bash
# Alle Komponententests, auf acht Prozesse verteilt.
if [ $# = 0 ]; then cmake --build build/release -j10 --target imperia_tests 2>&1 | grep -E "error|\*\*\*" && { echo "TESTS FEHLGESCHLAGEN: Übersetzung"; exit 1; }; fi   # nie ein veraltetes Testprogramm werten
T=${1:-build/release/imperia_tests}; O=$(mktemp -d "${TMPDIR:-/tmp}/imperia.XXXXXX"); N=8; rc=0; pids=()
for i in $(seq $N); do "$T" --teil $i/$N > "$O/$i" 2>&1 & pids+=($!); done
for p in "${pids[@]}"; do wait "$p" || rc=1; done
cat "$O"/*; rm -r "$O"; [ $rc = 0 ] && echo "ALLE TESTS BESTANDEN" || echo "TESTS FEHLGESCHLAGEN"; exit $rc
