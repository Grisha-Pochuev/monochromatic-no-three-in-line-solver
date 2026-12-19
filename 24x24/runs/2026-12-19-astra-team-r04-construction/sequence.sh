#!/usr/bin/env bash
# The prior round owns the CPU until its final status has actually been flushed.
set -euo pipefail
cd "$(dirname "$0")"
S=../2026-12-19-astra-team-r03-construction
R=../2026-12-19-astra-team-r02-construction
when() { date -u '+%Y-%m-%dT%H:%M:%SZ'; }
echo "$(when) R04 queued, awaiting the end of the prior work" > events.log
for (( a=0; a<360; ++a )); do
    if [[ -f "$S/global/solution37.txt" || -f "$S/restricted-lazy/solution37.txt" || -f "$S/rectwalk.37.txt" || -f "$S/flow37.37.txt" ]] ||
       grep -qs 'SAT-VERIFIED' "$S/end-probe.log"; then
        echo "$(when) skip next stage: examine an earlier solution candidate" >> events.log
        exit 0
    fi
    if grep -qs '^UNSAT ' "$S/global.log" "$S/restricted-lazy.log"; then
        echo "$(when) skip next stage: earlier global solver claim requires audit" >> events.log
        exit 0
    fi
    if grep -qs '^END R03 FIXED FIBRES$' "$S/end-probe.log"; then break; fi
    sleep 5
done
if ! grep -qs '^END R03 FIXED FIBRES$' "$S/end-probe.log"; then
    echo "$(when) queue timeout without affirmative prior completion marker" >> events.log
    exit 3
fi
echo "$(when) begin modular fragment join and residue rebuild" >> events.log
nice -n 19 g++ -O3 -std=c++17 residue_rebuild.cpp -o .residue-r04
nice -n 19 ./.residue-r04 residue 20261341 300 50000 "$R"/*witness.txt "$R"/progression/*.36.*.txt > residue.log
if [[ -f residue.37.txt ]]; then
    python3 -B "$R/verify_candidate.py" residue.37.txt > solution.audit.json
    echo "$(when) full 37 verified; retain coordinates and report" >> events.log
else
    python3 -B verify_cases.py residue.cases.log > scope.audit.jsonl
    nice -n 19 python3 -B verify_cases.py residue.cases.log --independent 12 --seconds 8 > residue-audit.log
    echo "$(when) modular fragment round complete; no native witness" >> events.log
fi
