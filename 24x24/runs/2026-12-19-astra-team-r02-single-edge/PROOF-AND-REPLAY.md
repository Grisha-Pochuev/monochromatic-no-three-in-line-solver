# Exact exclusion of the normalized 24×24 singleton at `(0,20)`

This is one part of the monochromatic checkerboard no-three-in-line problem. A configuration chooses all its points from one colour, and no Euclidean line may contain three of them. Use coordinates `0,…,23` and normalize to `x+y` even. This package excludes **37 points when the left edge contains exactly the point `(0,20)` and the other three edges contain exactly two points each**, and hence its board-isometric images. It does **not** exclude the other singleton positions or the cases where all four edges have two points. The known general interval is still **36 to 37**.

## Exact cover

The baseline integer line weights imply a deficiency budget of 165. The missing left-edge slot costs 80, and the point `(0,20)` costs 28. The two diagonal occupancy words therefore have joint budget at most 57. They are in increasing `x+y` order (0 through 46 in steps of 2) and increasing `x-y` order (−22 through 22 in steps of 2). The complete budgeted family has 6,596 pairs. The independent integer geometry/flow screen excludes 6,392 and reproduces exactly the 204 remaining words in `inputs/diagonal20-open.keys`. The words are indexed starting at zero. The exact disjoint cover of those 204 is:

| Verification mode | Profiles |
|---|---:|
| Native exhaustive trees or immediate exact native boxes | 73 |
| Exact root integer linear certificates | 109 |
| Complete exact linear-certificate trees | 3 |
| Complete native / integer-certificate suffix trees | 4 |
| Complete mixed native / DRAT suffix tree | 1 |
| Whole-profile propositional proof (possibly after separately checked suffix exclusions) | 14 |

`manifests/COVER.json` lists the exact index sets. The last profile to close was **45**, with 20 disjoint frozen gates: 16 separately checked native/integer exclusions, two separately checked propositional exclusions, and one independently accepted DRAT covering the last two gates jointly. Those last gates are sets of allowable completions, not two purported individual placements.

## Contents and replay

- `baseline/`: public reference verifier and the singleton-20 data it consumes.
- `source/`: native generator and independent reader, exact integer/moment/flow checks, CNF builders, and independent `drat-trim.c`.
- `inputs/`: diagonal word list, checked proof metadata, exact linear records and native inputs; four original DRUP and one original DRAT streams.
- `manifests/`: exact profile partition, independent geometry logs, SHA-256 checksums, and trace regeneration plan.
- `vendor/`: the pinned public Kissat 4.0.4 source, including its MIT licence.

Use Linux, Python 3.10+ (standard library only), GCC/G++ with C++20, make, and several GB of temporary storage. Do not use Python's `-O`, which disables assertions. The full replay needs significant CPU time, sequentially on one core; there is no timeout counted as a proof. Diagnostics below do not claim a complete proof.

```sh
python3 -B reproduce.py --cover-only
python3 -B reproduce.py --structure
python3 -B reproduce.py --profile 45
python3 -B reproduce.py --full
```

With `--full`, the geometry, all verified integer certificates, native streams, and propositional proofs are rechecked. Native streams are regenerated from exact branch budgets and must match the archived raw SHA-256; a separately implemented native reader must accept every event and dead leaf. For each SAT proof, the regenerated DIMACS must match the archived CNF SHA-256 **before** any proof is attempted. The five retained original compressed proofs are checked against both archived compressed and raw checksums and then passed to DRAT-trim. For the other 15 DRATs, the included solver builds a new trace for the byte-identical CNF and DRAT-trim independently verifies it. The original raw and compressed SHA-256 values for every omitted trace are in `manifests/TRACE-PLAN.json`. The replay prints whether the newly generated raw bytes are identical; a different platform or compiler may emit a different valid trace. Use `--strict-trace` to require byte-identical raw regeneration, or `--proof-dir DIR` to supply original streams where available. A digest or Kissat's UNSAT status alone is not accepted as a proof. The final acceptance is an independently validated, empty cover remainder.

The reference is [Max Cohen's 24×24 certificate and public bound](https://github.com/cohenmax95/checkerboard-no-three-in-line-n24/tree/d58f141730751262335cebf8cf9e3b673a9239c0). Their original MIT notice is retained in `baseline/Cohen-LICENSE.txt`. The specific baseline verifier and data are from [the public first-pass checkpoint](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/67517fff38e14f32f198bc2acbe5d8947bb6625c/24x24/runs/2026-12-19-astra-first-pass/upper). DRAT-trim's authors and MIT notice are in its source; the Kissat archive contains its upstream MIT licence.
