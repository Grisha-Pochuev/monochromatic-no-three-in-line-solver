#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
R07=../2026-12-19-astra-team-r07-construction
exec 8>.worker.lock
flock -n 8
test ! -e pair19.log
python3 -B build.py
nice -n 19 g++ -O3 -std=c++17 .pair19.generated.cpp -o .pair19
nice -n 19 ./.pair19 --fixture "$R07/away-37.txt" | tee partition-fixture.log
# Exact small-graph reference oracle inherited unchanged from pinned R09.
nice -n 19 ./.pair19 --kernel-fixture "$R07/away-37.txt" | tee kernel-fixture.log
printf '%s\n' '19 20 250 155 18 mode2' > scope.txt
printf 'Started R10 %s\n' "$(date -u +%FT%TZ)" > events.log
nice -n 19 timeout -s TERM 161 ./.pair19 "$R07/away-37.txt" 155 18 20 250 found37.txt > pair19.log
printf 'Ended R10 %s\n' "$(date -u +%FT%TZ)" >> events.log
