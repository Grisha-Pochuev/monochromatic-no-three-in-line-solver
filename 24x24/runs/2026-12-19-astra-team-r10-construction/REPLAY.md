# Reproduce R10 shell records

Input commit: `f4bfa5d5efca838d8cf7e717f5b0247687d8794e` in the same project. This directory requires sibling R07 `away-37.txt`, `reverse_repair.cpp` and sibling R09 `shell11_kernel.cpp`, `production.audit.json`. All SHA-256 pins are in audit.py; build.py independently pins C++ source before generation.

```sh
sha256sum -c SHA256SUMS
nice -n 19 python3 -B audit.py | cmp - verified.audit.json
python3 -B build.py
nice -n 19 g++ -O3 -std=c++17 .pair19.generated.cpp -o .pair19
A=../2026-12-19-astra-team-r07-construction/away-37.txt
nice -n 19 ./.pair19 --fixture "$A" | cmp - partition-fixture.log
nice -n 19 ./.pair19 --kernel-fixture "$A" | cmp - kernel-fixture.log
```

On a fresh copy without the saved run outputs, `bash run.sh` executes the exact one-CPU workflow. It runs only first index 19, second indices 20–250, distance eleven. The fixture and live solver log each branch separately. Timing may differ; on a finished run that does not hit a cap, indices, classifications and integer search counters should agree. Prior unknown work is not reused as a certified exclusion. The read-only Python audit checks all pair gates and capacity exclusions independently but does not itself rerun the 220 completed solver branches.
