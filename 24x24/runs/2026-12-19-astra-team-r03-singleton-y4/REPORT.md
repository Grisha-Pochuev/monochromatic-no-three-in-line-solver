# Exact singleton y=4, round R03

On the 24×24 even-parity board with 37 points and no collinear triple, we consider the left edge exactly `(0,4)` and the other three edges exactly two. This package does not change the separately proved y=20 case or the whole-board bound 36–37.

The inherited geometry leaves 392 of 23,148 diagonal S/D words, 322 already excluded by checked integer LP. New strict exclusions: **8** (19, 41, 53, 161, 230, 233, 265, 356). **62** such words remain (see `FRONTIER.json`). Unknown estimates or a solver's bare UNSAT are never accepted.

## New method and exact cover

The joined filter requires residue-0 margins of an exact mod-3 quotient table to agree with the horizontal and vertical vacancy second moments modulo 3. It imposes those simultaneous residue bounds and independently verified crop caps. Each optional adaptive cap is backed by an integer upper envelope on the exact child projection; a reused parent vector is validated anew against the actual child. The procedure splits only on a fixed-occupancy line and enumerates every possible choice of its remaining cells. Branches without an integer contradiction are retained under disjoint gates. A closed grouped proof must then include a complete independently accepted DRAT for the exact gated remainder, tied to the canonical rebuilt DIMACS checksum. The transport pilot uses integer potentials on the exact S/D network, not the reported output of a min-cost solver.

| Profile | Exhaustive gates | Integer cuts | Remainder for DRAT | Status |
| --- | ---: | ---: | ---: | --- |
| 19 | 4 | 0 | 4 | Exact complete group |
| 41 | 4 | 0 | 4 | Exact complete group |
| 53 | 3 | 0 | 3 | Exact complete group |
| 161 | 3 | 3 | 0 | Exact complete group |
| 230 | 3 | 2 | 1 | Exact complete group |
| 233 | 4 | 0 | 4 | Exact complete group |
| 265 | 4 | 3 | 1 | Exact complete group |
| 356 | 2 | 0 | 2 | Exact complete group |

The first eight root probes took 16.211 CPU-seconds and all 70 root probes were independently rechecked, with no complete root cuts. Three adaptive root probes found 528 profile-specific tighter caps, still with no root exclusion. Those fixed bounds and child splits were calculated on one low-priority CPU.

## Reproduce

From this directory use Python 3.10+ without optimization and GCC (for DRAT-trim). No LP solver, network, or original scratch files are needed to verify. All accepted compressed DRATs are included, with exact DIMACS, raw, and gzip SHA-256 values in their audit records.

```sh
sha256sum -c SHA256SUMS
python3 -B verify_r03.py --verify-geometry
```

To continue, use the actual `remaining_y4_ids` only. Exact branching checkpoints with status UNKNOWN are kept; further refinements should extend rather than repeat them. For fresh profile trials, the optional coefficient generator uses SciPy/HiGHS and the optional proof generator uses Kissat with `group_y4.py --solver PATH --seconds 75 INDEX`; mathematical status is determined by the independent checks above.

References: [Cohen's public 24×24 verification repository](https://github.com/cohenmax95/checkerboard-no-three-in-line-n24/tree/d58f141730751262335cebf8cf9e3b673a9239c0) and [the public inherited first pass](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/67517fff38e14f32f198bc2acbe5d8947bb6625c/24x24/runs/2026-12-19-astra-first-pass/upper). The inherited MIT notice and the independent DRAT-trim notice are preserved.
