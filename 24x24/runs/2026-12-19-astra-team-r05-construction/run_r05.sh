#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
R02=../2026-12-19-astra-team-r02-construction
R03=../2026-12-19-astra-team-r03-construction
R04=../2026-12-19-astra-team-r04-construction
grep -q 'completed remaining two-residue independent replays' "$R04/events.log"
when(){ date -u '+%Y-%m-%dT%H:%M:%SZ'; }
echo "$(when) R05 waiting for finalized model source and guard checker" > events.log
for ((a=0;a<90;++a)); do [[ -s search_r05.py ]] && break; sleep 3; done
[[ -s search_r05.py ]]
python3 - <<'PY'
from pathlib import Path
p=Path("search_r05.py")
s=p.read_text()
if "import gzip,struct" in s:
    s=s.replace("import gzip,struct","import base64,gzip,struct")
    s=s.replace('for k in (*MODE_NAMES,"frame-bdd.nodes","frame-quads.json"):', 'for k in (*MODE_NAMES,"frame-bdd.nodes","frame-quads.json","frame-bridge-rows.b64"):')
    s=s.replace('  for x,y,z in itertools.product((False,True),repeat=3):\n    assert True or not x or not y or z','  for g,x,y,z,b in itertools.product((False,True),repeat=5):\n    clause=not g or not x or not y or (z if b else not z)\n    assert clause==(not (g and x and y) or (z==b))')
    s=s.replace('  B0=B/"2026-12-19-astra-team-r02-no-corner"/"diag"/"frame-bridge-rows.bin.gz"\n  raw=gzip.decompress(B0.read_bytes());assert sha(raw)==m["frame_rows_source_sha256"]==HROW','  B0=H/"inputs"/"frame-bridge-rows.b64"\n  raw=gzip.decompress(base64.b64decode(B0.read_bytes()));assert sha(raw)==m["frame_rows_source_sha256"]==HROW')
    s=s.replace('"guard_clause_truth_assignments":16','"guard_clause_truth_assignments":48')
    p.write_text(s)
PY
python3 -B search_r05.py --run audit --seed 20261346 --audit-only > guard.audit.log
echo "$(when) R05 begin global strong guarded model" >> events.log
nice -n 19 python3 -B search_r05.py --run global --seed 20261346 --phase exact --focus global \
    --seconds 240 --chunk 83 --hint "$R02/r02-global.near.txt" > global.log
if [[ -f global/solution37.txt ]]; then
    python3 -B "$R02/verify_candidate.py" global/solution37.txt
elif [[ -f global/UNSAT-await-independent-replay.smt2 ]]; then
    echo "$(when) global solver-only UNSAT; pause until independent verification" >> events.log
else
    echo "$(when) R05 begin lazy no-corner constructive model" >> events.log
    nice -n 19 python3 -B search_r05.py --run lazy --seed 20261347 --phase lazy --focus no-corner \
       --seconds 240 --chunk 83 --hint "$R03/restricted-lazy/best-trial.txt" > lazy.log
    if [[ -f lazy/solution37.txt ]]; then python3 -B "$R02/verify_candidate.py" lazy/solution37.txt; fi
fi
echo "$(when) R05 first guarded portfolio complete" >> events.log
