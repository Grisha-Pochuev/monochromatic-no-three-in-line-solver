#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
when(){ date -u '+%Y-%m-%dT%H:%M:%SZ'; }
echo "$(when) R07 preparation verified; waiting only for native source" > events.log
python3 -B seed_audit.py | cmp - anchor.audit.json
for ((a=0;a<90;++a)); do [[ -s repair.cpp ]] && break; sleep 2; done
[[ -s repair.cpp ]]
echo "$(when) R07 start exact hitting-set repair d=0..9" >> events.log
nice -n 19 g++ -O3 -std=c++17 repair.cpp -o .repair-37
status=0
nice -n 19 timeout -s TERM 85 ./.repair-37 away-37.txt 0 9 80 native.37.txt > native.log || status=$?
if [[ "$status" != 0 && "$status" != 124 ]]; then echo "$(when) R07 native setup/runtime error $status" >> events.log; exit "$status"; fi
echo "$(when) R07 native repair done, code $status" >> events.log
if [[ -f native.37.txt ]]; then
 python3 -B ../2026-12-19-astra-team-r02-construction/verify_candidate.py native.37.txt > native.audit.json
fi
