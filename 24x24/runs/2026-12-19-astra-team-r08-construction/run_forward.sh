#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
R07=../2026-12-19-astra-team-r07-construction
R02=../2026-12-19-astra-team-r02-construction
when(){ date -u '+%Y-%m-%dT%H:%M:%SZ'; }
for ((a=0;a<90;++a)); do grep -q 'R08 bounded guarded shard pass complete' events.log && break; sleep 3; done
grep -q 'R08 bounded guarded shard pass complete' events.log
if [[ -f shell10.37.txt ]]; then echo "$(when) R08 forward skipped: actual witness" >> events.log; exit 0; fi
floor=$(python3 - <<'PY'
import re
from pathlib import Path
k=0
for l in Path("shell10.log").read_text().splitlines():
 m=re.match(r"^first (\d+) coordinate [0-9]+ [0-9]+ status (PRUNED|EXHAUSTED)",l)
 if not m: continue
 assert int(m[1])==k
 k+=1
print(k)
PY
)
if [[ "$floor" = 251 ]]; then echo "$(when) R08 forward skipped: complete original partition" >> events.log; exit 0; fi
printf '%s\n' "$floor" > forward.floor.txt
echo "$(when) R08 begin deletion-first complement, indices >= $floor only" >> events.log
nice -n 19 g++ -O3 -std=c++17 forward_tail.cpp -o .forward-tail
status=0
nice -n 19 timeout -s TERM 60 ./.forward-tail "$R07/away-37.txt" 10 10 55 forward.37.txt "$floor" > forward.log || status=$?
if [[ "$status" != 0 && "$status" != 124 ]]; then echo "$(when) R08 forward failed code $status" >> events.log; exit "$status"; fi
if [[ -f forward.37.txt ]]; then python3 -B "$R02/verify_candidate.py" forward.37.txt > forward.witness.json; fi
echo "$(when) R08 complement pass complete; code $status" >> events.log
