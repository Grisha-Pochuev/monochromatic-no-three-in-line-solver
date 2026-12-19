#!/bin/bash
# Sequential portfolio; run only after the stage-one process has stopped.
set -u
seed_dir="$(cd "$1" && pwd)"
mkdir -p progression
log=progression/portfolio.log
stamp(){ printf '%s %s\n' "$(date -u +%FT%TZ)" "$*" | tee -a "$log"; }
# The automatic final check will reject a purported SAT output containing any collinear triple.
done37(){
 for p in r02-global.37.txt progression/proj.37.txt progression/lazy/solution37.txt progression/dense/solution37.txt progression/proj2.37.txt progression/fibre1/solution37.txt progression/fibre2/solution37.txt progression/fibre3/solution37.txt progression/fibre1.native37.txt progression/fibre2.native37.txt progression/fibre3.native37.txt; do
  [ -f "$p" ] || continue
  if python3 -B verify_candidate.py "$p" | tee -a "$log" | grep -q '"valid": true'; then
   stamp "VALID 37: $p"; return 0
  fi
 done
 return 1
}
done37 && exit 0
args=()
if [ -f r02-global.near.txt ]; then args+=(--hint r02-global.near.txt); fi
stamp "Start lazy four-direction PB, seed 20261224"
nice -n 19 python3 -B lazy_pb.py --seconds 660 --chunk 205 --seed 20261224 --start 0 --run progression/lazy "${args[@]}" > progression/lazy.log 2>&1
stamp "Lazy PB exit $?"
done37 && exit 0
stamp "Start projection-preserving trades and stronger four-projection budget, seed 20261225"
nice -n 19 g++ -O3 -std=c++17 projection_trade.cpp -o progression/.projection_trade || exit 3
native=( "$seed_dir/published36.txt" progression/proj 20261225 720 "$seed_dir/flammen36.txt" "$seed_dir/flammen18-36.txt" "$seed_dir/multi-series.36.12.txt" "$seed_dir"/seeds/*.txt )
if [ -f r02-global.near.txt ]; then native+=(r02-global.near.txt); fi
if [ -f progression/lazy/best-trial.txt ]; then native+=(progression/lazy/best-trial.txt); fi
nice -n 19 progression/.projection_trade "${native[@]}" > progression/proj.log 2>&1
stamp "Projection trade exit $?"
done37 && exit 0
args=()
if [ -f progression/proj.near.txt ]; then args+=(--hint progression/proj.near.txt); fi
stamp "Start all geometric constraints PB, seed 20261226"
nice -n 19 python3 -B lazy_pb.py --seconds 540 --chunk 168 --seed 20261226 --start 2 --run progression/dense "${args[@]}" > progression/dense.log 2>&1
stamp "Full PB exit $?"
done37 && exit 0
native=( "$seed_dir/published36.txt" progression/proj2 20261227 660 "$seed_dir/flammen36.txt" "$seed_dir/flammen18-36.txt" "$seed_dir/multi-series.36.12.txt" "$seed_dir"/seeds/*.txt )
for p in progression/proj.near.txt progression/lazy/best-trial.txt progression/dense/best-trial.txt; do
 if [ -f "$p" ]; then native+=("$p"); fi
done
stamp "Start diversified trade/repair seed 20261227"
R02_PROFILE_BIAS=1 nice -n 19 progression/.projection_trade "${native[@]}" > progression/proj2.log 2>&1
stamp "Diversified trade/repair exit $?"
done37 && exit 0
nice -n 19 g++ -O3 -std=c++17 fibre.cpp -o progression/.fibre || exit 4
num=0
for profile in progression/proj.profile.txt progression/proj2.profile.txt progression/lazy/best-trial.txt; do
 [ -f "$profile" ] || continue
 num=$((num+1)); stem=progression/fibre$num
 stamp "Start exact fibre of $profile (same four-direction counts, all cells free)"
 nice -n 19 python3 -B lazy_pb.py --seconds 115 --chunk 115 --seed $((20261227+num)) --start 2 --run "$stem" --profile "$profile" --hint "$profile" > "$stem.log" 2>&1
 stamp "Fibre $num exit $?"
 done37 && exit 0
 stamp "Fibre $num independent exact-branching check (45 seconds maximum)"
 nice -n 19 progression/.fibre "$profile" 45 "$stem.native37.txt" > "$stem.native.log" 2>&1
 stamp "Fibre $num native exit $?"
 done37 && exit 0
done
stamp "Bounded portfolio ended without a verified 37"
