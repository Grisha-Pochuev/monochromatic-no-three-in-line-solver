#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
R02=../2026-12-19-astra-team-r02-construction
when(){ date -u '+%Y-%m-%dT%H:%M:%SZ'; }
for ((a=0;a<170;++a)); do
    if compgen -G 'window-*-pb.37.txt' > /dev/null; then exit 0; fi
    grep -q 'R06 rank pilot complete' events.log && break
    sleep 4
done
grep -q 'R06 rank pilot complete' events.log
if [[ -f rank.37.txt ]]; then echo "$(when) R06 skip reverse verifier after an actual rank witness" >> events.log; exit 0; fi
echo "$(when) R06 begin independent complement-first vertex-cover checks" >> events.log
nice -n 19 g++ -O3 -std=c++17 reverse_cover.cpp -o .reverse-cover
i=0
for f in new-36-witness.txt second-new-36-witness.txt third-new-36-witness.txt; do
 i=$((i+1)); status=0
 nice -n 19 timeout -s TERM 38 ./.reverse-cover "$R02/$f" 9 35 "window-$i-reverse.37.txt" > "window-$i-reverse.log" || status=$?
 if [[ "$status" != 0 && "$status" != 124 ]]; then
    echo "$(when) R06 reverse verifier error $status for control $i" >> events.log; exit "$status"
 fi
 echo "$(when) R06 reverse end for control $i, code $status" >> events.log
 if [[ -f "window-$i-reverse.37.txt" ]]; then
    python3 -B "$R02/verify_candidate.py" "window-$i-reverse.37.txt" > "window-$i-reverse.audit.json"
    break
 fi
done
echo "$(when) R06 complement-first verification complete" >> events.log
