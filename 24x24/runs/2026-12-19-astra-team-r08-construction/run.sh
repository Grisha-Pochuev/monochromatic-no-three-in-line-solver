#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
R07=../2026-12-19-astra-team-r07-construction
R02=../2026-12-19-astra-team-r02-construction
when(){ date -u '+%Y-%m-%dT%H:%M:%SZ'; }
echo "$(when) R08 pinned startup" > events.log
python3 -B "$R07/seed_audit.py" | cmp - "$R07/anchor.audit.json"
for ((a=0;a<90;++a)); do [[ -s packed_shell10.cpp ]] && break; sleep 2; done
[[ -s packed_shell10.cpp ]]
nice -n 19 g++ -O3 -std=c++17 packed_shell10.cpp -o .shell10
nice -n 19 ./.shell10 --fixture > fixtures.log
grep -q '^FIXTURES cases ' fixtures.log
echo "$(when) R08 fixture passed; begin exact d=10 only" >> events.log
status=0
nice -n 19 timeout -s TERM 110 ./.shell10 "$R07/away-37.txt" 105 0 250 shell10.37.txt > shell10.log || status=$?
if [[ "$status" != 0 && "$status" != 124 ]]; then echo "$(when) R08 failed with code $status" >> events.log; exit "$status"; fi
if [[ -f shell10.37.txt ]]; then python3 -B "$R02/verify_candidate.py" shell10.37.txt > shell10.witness.json; fi
echo "$(when) R08 bounded guarded shard pass complete; code $status" >> events.log
