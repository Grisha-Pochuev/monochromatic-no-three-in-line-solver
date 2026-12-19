#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
R02=../2026-12-19-astra-team-r02-construction
when(){ date -u '+%Y-%m-%dT%H:%M:%SZ'; }
for ((a=0;a<140;++a)); do grep -q 'R06 exact windows complete' events.log && break; sleep 4; done
grep -q 'R06 exact windows complete' events.log
if compgen -G 'window-*-pb.37.txt' > /dev/null; then
    echo "$(when) R06 skip rank pilot: actual 37 in exact stage" >> events.log; exit 0
fi
echo "$(when) R06 start independent constructive fixed-incidence rank pilot" >> events.log
nice -n 19 g++ -O3 -std=c++17 rank_graph.cpp -o .rank-graph
nice -n 19 ./.rank-graph rank 20261354 150 "$R02"/{new,second-new,third-new}-36-witness.txt > rank.log
if [[ -f rank.37.txt ]]; then python3 -B "$R02/verify_candidate.py" rank.37.txt > rank-37.audit.json; fi
echo "$(when) R06 rank pilot complete" >> events.log
