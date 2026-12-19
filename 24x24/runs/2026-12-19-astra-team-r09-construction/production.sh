#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
exec 9>.wave.lock
flock -n 9
if grep -q '^production-' windows.tsv; then echo 'production already has evidence, will not restart'; exit 2; fi
# Previously registered, mutually disjoint scopes; exact d=11 only.
declare -a windows=('production-six 6 6 33' 'production-eight 8 8 33' 'production-late 10 250 190' 'production-early 0 3 290')
hard=300
SECONDS=0
printf 'Started production wave at %s hard wall %ss\n' "$(date -u +%FT%TZ)" "$hard" >> events.log
for row in "${windows[@]}"; do
    read -r name lo hi preferred <<< "$row"
    remaining=$(( hard - SECONDS ))
    if (( remaining <= 8 )); then
        printf 'Wave unentered: %s %s %s at wall %s\n' "$name" "$lo" "$hi" "$SECONDS" >> events.log
        continue
    fi
    limit=$(( remaining-7 ))
    (( limit > preferred )) && limit=$preferred
    rc=0
    bash run-range.sh "$name" "$limit" "$lo" "$hi" 2 || rc=$?
    printf 'Wave done: %s rc=%s at wall %s\n' "$name" "$rc" "$SECONDS" >> events.log
    # Keep every completed shard on disk; never retry an incomplete window.
    if [[ -s "$name.37.txt" ]]; then break; fi
done
printf 'Ended production wave at %s elapsed %ss\n' "$(date -u +%FT%TZ)" "$SECONDS" >> events.log
