#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
when(){ date -u '+%Y-%m-%dT%H:%M:%SZ'; }
for ((a=0;a<90;++a)); do grep -q 'R07 native repair done' events.log && break; sleep 4; done
grep -q 'R07 native repair done' events.log
if [[ -f native.37.txt ]]; then echo "$(when) R07 reverse skipped after actual native witness" >> events.log; exit 0; fi
echo "$(when) R07 start independent complement-first vertex-cover repair" >> events.log
nice -n 19 g++ -O3 -std=c++17 reverse_repair.cpp -o .reverse-repair
status=0
nice -n 19 timeout -s TERM 60 ./.reverse-repair away-37.txt 9 55 reverse.37.txt > reverse.log || status=$?
if [[ "$status" != 0 && "$status" != 124 ]]; then echo "$(when) R07 reverse setup/runtime error $status" >> events.log; exit "$status"; fi
echo "$(when) R07 reverse verification done, code $status" >> events.log
if [[ -f reverse.37.txt ]]; then
 python3 -B ../2026-12-19-astra-team-r02-construction/verify_candidate.py reverse.37.txt > reverse.audit.json
fi
