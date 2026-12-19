#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
R02=../2026-12-19-astra-team-r02-construction
R05=../2026-12-19-astra-team-r05-construction
grep -q 'R05 diagnostic verification stopped' "$R05/events.log"
when(){ date -u '+%Y-%m-%dT%H:%M:%SZ'; }
echo "$(when) R06 waiting for independent orbit deduplication" > events.log
for ((a=0;a<90;++a)); do [[ -s controls.audit.json && -f independent_window.py ]] && break; sleep 2; done
[[ -s controls.audit.json && -f independent_window.py ]]
R01=../2026-12-19-astra-first-pass/construction
if [[ -f "$R01/code/local.cpp" ]]; then
    cp "$R01/code/local.cpp" .native-r01-local.cpp
else
    : "${R01_CONSTRUCTION_ZIP:?need the published R01 code tree or R01_CONSTRUCTION_ZIP}"
    unzip -p "$R01_CONSTRUCTION_ZIP" 24x24/runs/2026-12-19-astra-first-pass/construction/code/local.cpp > .native-r01-local.cpp
fi
sha256sum .native-r01-local.cpp > native-code.sha256
g++ --version | head -1 > compiler.txt
nice -n 19 g++ -O3 -std=c++17 .native-r01-local.cpp -o .native-window
i=0
for f in new-36-witness.txt second-new-36-witness.txt third-new-36-witness.txt; do
 i=$((i+1)); echo "$(when) R06 native exact radius 0 through 9 for control $i" >> events.log
 state=0
 nice -n 19 timeout -s TERM 110 ./.native-window "$R02/$f" 0 9 > "window-$i-native.log" || state=$?
 if [[ "$state" != 0 && "$state" != 124 ]]; then
     echo "$(when) native engine error $state for control $i" >> events.log; exit "$state"
 fi
 echo "$(when) R06 native end for control $i, code $state" >> events.log
 nice -n 19 python3 -B independent_window.py "$R02/$f" "window-$i-native.log" \
  --seconds 40 --random-seed "$((20261350+i))" --out "window-$i-pb" > "window-$i-pb.json"
 if [[ -f "window-$i-pb.37.txt" ]]; then
    echo "$(when) R06 independently verified actual 37 in control $i" >> events.log; break
 fi
done
echo "$(when) R06 exact windows complete" >> events.log
