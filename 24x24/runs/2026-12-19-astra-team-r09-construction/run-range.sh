#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
if (($#!=5)); then echo 'usage: run-range.sh LABEL SECONDS FIRST LAST MODE' >&2; exit 2; fi
label=$1
lim=$2
first=$3
last=$4
mode=$5
[[ $label =~ ^[a-z0-9][a-z0-9-]*$ && $lim =~ ^[1-9][0-9]*$ && $first =~ ^[0-9]+$ && $last =~ ^[0-9]+$ && $mode =~ ^[012]$ ]]
[[ ! -e run-"$label".log ]]
exec 8>.worker.lock
flock -n 8
R07=../2026-12-19-astra-team-r07-construction
if [[ ! -x ./.shell11_kernel ]]; then nice -n 19 g++ -O3 -std=c++17 shell11_kernel.cpp -o .shell11_kernel; fi
printf '%s %s %s %s %s\n' "$label" "$lim" "$first" "$last" "$mode" >> windows.tsv
printf 'Started %s at %s\n' "$label" "$(date -u +%FT%TZ)" >> events.log
rc=0
nice -n 19 timeout -s TERM "$((lim+5))" ./.shell11_kernel "$R07/away-37.txt" "$lim" "$first" "$last" "$label.37.txt" "$mode" > run-"$label".log || rc=$?
printf 'Ended %s rc=%s at %s\n' "$label" "$rc" "$(date -u +%FT%TZ)" >> events.log
exit "$rc"
