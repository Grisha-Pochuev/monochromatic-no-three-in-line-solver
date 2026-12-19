# Reproducing construction round 2

All commands are from this run directory. Keep transient outputs in a local `replay/` or `progression/` folder; do not commit executables. The portable solver code is included. GNU C++17 and Python 3 are sufficient for the native phases. The PB phase also needs local `libz3.so.4` (tested version 4.13.3); it uses only the Python standard library and the C API. One low-priority worker throughout; no GPU or remote job.

## Inputs

Use the repository baseline `67517fff38e14f32f198bc2acbe5d8947bb6625c`. The three first-pass 36 point files come from the pinned `24x24/runs/2026-12-19-astra-first-pass/construction/witnesses/`. External sources are intentionally pulled separately:

- [Cohen 24 even 36, v1.1.0](https://raw.githubusercontent.com/cohenmax95/checkerboard-no-three-in-line-n24/v1.1.0/construction_p0_36.json)
- [Cohen 23 even 35, v1.0.0](https://raw.githubusercontent.com/cohenmax95/checkerboard-no-three-in-line-n23/v1.0.0/construction_p0_35.json)
- [Pochuev 23 odd 35, pinned commit](https://raw.githubusercontent.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/c37a7242c150ab2e41da7b10c9a49370e7abe1af/23x23/config_35.json)
- [Flammenkamp classical order-19 asymmetric census](https://wwwhomes.uni-bielefeld.de/achim/no3in/download/solutions_by_symmetry/iden/n19_iden), line 1,877 (one-based) for a 35-cell rotated crop.

Save them for example as `replay/cohen24.json`, `replay/cohen23.json`, `replay/pochuev23.json` and `replay/n19_iden`. Then:

```sh
python3 -B prepare_seeds.py --prior ../2026-12-19-astra-first-pass/construction \
  --cohen24 replay/cohen24.json --cohen23 replay/cohen23.json \
  --pochuev23 replay/pochuev23.json --flammen19 replay/n19_iden --out replay/inputs
```

The previous exact radii and two-source unions are not repeated. The known 36s are only optional restart controls, while some cycles start with no retained points. In the native code, full-board reference overlap preferences steer parts of the search; they do not prove global impossibility. All coordinates are zero-based, with even colour used by convention.

## Main phases

```sh
g++ -O3 -std=c++17 global_repair.cpp -o replay/global_repair
I=replay/inputs
nice -n 19 replay/global_repair "$I/published36.txt" r02-global 20261223 600 \
  "$I/flammen36.txt" "$I/flammen18-36.txt" "$I/multi-series.36.12.txt" "$I"/seeds/*.txt \
  > global-repair.log
bash sequential_portfolio.sh replay/inputs
```

Run the phases sequentially, not together. Exact repair holds a random 21–28-cell valid subconfiguration of the current attempt and tries to add enough new cells with no geometric conflict and within Cohen's integer projection budget. It is not a census of all retained sets. Each repair tree has an explicit per-tree node cap. Heuristic moves and restarts are repeatable for identical inputs *up to wall-time effects*. An interrupted initial preflight is intentionally not evidentiary.

The PB model uses 288 Boolean occupancy variables, cardinality exactly 37, exact line capacity and the rational integer-budget propagation. The lazy version initially enforces only the four main direction families; every actual violation returned by Z3 adds its full maximal-line constraint, rather than one arbitrary triple. Resume a lazy search using the same arguments plus `--resume` and its saved `active.json`. This retains added geometric constraints, not Z3's internal learnt clauses. A fresh seed can make continuation useful on a timed-out model. An `UNSAT.smt2` file is the solver input; without a proof object and independent verification, it is not itself a certified upper bound. Only an independently checked exact solution can close the problem constructively.

The trade phase supports 4-cell exchanges preserving all row, column and diagonal occupancies. All 2,420 minimum exchange templates are generated using the independently verified classification in [TRADES.md](TRADES.md); both square sets are additionally checked for zero signed balance in every literal projection line. Its candidate repair bound separately minimizes point excess in each family, allocating one quarter of the charge to each; using the four independent minima only lowers the total necessary charge. The optional fixed-fibre tests free every cell but keep the precise four arrays of projection counts from just one trial. A negative fixed-fibre result does not eliminate other profiles.

## Audit a candidate

```sh
python3 -B verify_candidate.py candidate37.txt
```

The checker verifies board, colour, distinctness and **all 7,770 triple determinants**, without invoking any solver. To inspect an *invalid* attempt, explicitly pass `--describe-rejection`. Its printed `"valid": false` is not a construction. For identical raw scores, keep the full set and list of bad triples, not only a score.

## Finished R02 evidence and the overfull variant

The reference build environment was GNU C++ 14.2.0, Python 3.12.16 and local Z3 4.13.3.0. The portable input records and flags above are authoritative; wall times and heuristic move counts can vary on other computers. There are no bundled native executables and no preflight-only artifacts.

The extra sequential 38-to-37 phase runs the compound-component check first, then a short 38-cell search. It validates a potential full 37 only after finding a common hit or a complete exact repair:

```sh
g++ -O3 -std=c++17 overfull.cpp -o replay/overfull
I=replay/inputs
nice -n 19 replay/overfull "$I/published36.txt" progression/oversize 20261231 300  "$I/flammen36.txt" "$I/flammen18-36.txt" "$I/multi-series.36.12.txt" "$I"/seeds/*.txt  new-36-witness.txt second-new-36-witness.txt progression/proj.near.txt progression/proj2.near.txt  progression/proj.profile.txt progression/proj2.profile.txt
```

For the terminal record kept in this directory, the quickest audits are:
```sh
python3 -B direct_extension.py new-36-witness.txt second-new-36-witness.txt third-new-36-witness.txt
python3 -B relaxation37_audit.py
python3 -B trade_five_no.py
python3 -B merge_verified_profiles.py
```
`merge_verified_profiles.py` checks the evidence bindings and the 19 canonical profile IDs. To repeat the actual native and PB decision for a selected input file in that ledger, use [FIBRES.md](FIBRES.md) and [SCOUT.md](SCOUT.md) with its exact coordinate file. Bulky solver-generated SMT-LIB text is not part of this package; it can be regenerated from these commands, and recording its formula is not a substitute for checking an UNSAT proof.
