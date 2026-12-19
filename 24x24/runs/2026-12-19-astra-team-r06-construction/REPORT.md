# 24 × 24 construction R06: three new exact windows and a rank-embedding pilot

The maximum remains **36 or 37**. R05 was archived and published before this round. The three new R02 size-36 bases differ from every R01 control under all eight board isometries. The direct exact check covers 7,140 triples per input. The maximum overlap with the six old comparison boards for each new seed is 10, 8 and 10; the first and third new bases can share 28 cells after an isometry, so these two new neighborhoods are not claimed disjoint. They do not duplicate any prior literal base.

Use one native CPU with low priority. Around each new base check shells of replacing 0 to 9 base points (and inserting one extra point), with native caps and a separately constrained full all-lines Boolean replay at the last genuinely completed shell. A shell timeout does not eliminate that shell. This is a geometric neighborhood only. The new constructive method is attempted only afterwards: remap whole parity ranks of a chosen incidence graph while measuring collinearity in every slope. It can leave the exact Hamming neighborhoods, and has no implication about layouts with other incidence graphs.

## Checked end state · 2026-12-19T18:22:43Z

The three base windows share a single low-priority CPU with all later stages. No valid size-37 arrangement was found; the 36–37 interval remains unchanged.

The direct native method covered **405,428,388 baseline deletion masks** in completed shells over the three nonisometric R02 bases. The native and independent proof-level cut is listed separately for each seed:
- Base 1, `new-36-witness.txt`: completed native d=0…9, PB UNKNOWN:timeout, complement-first completed through 8. With both agreeing, any true 37 intersects this base (or any of its isometries) in at most **27 cells**. These are local restrictions only.
- Base 2, `second-new-36-witness.txt`: completed native d=0…9, PB UNKNOWN:timeout, complement-first completed through 9. With both agreeing, any true 37 intersects this base (or any of its isometries) in at most **26 cells**. These are local restrictions only.
- Base 3, `third-new-36-witness.txt`: completed native d=0…9, PB UNKNOWN:timeout, complement-first completed through 8. With both agreeing, any true 37 intersects this base (or any of its isometries) in at most **27 cells**. These are local restrictions only.

## Fixed-incidence rank experiment

The pilot deduplicated **65** parity-labelled abstract row/column incidence types. For a selected seed type from each of the three base windows, it completely checked one same-parity swap along each dimension, 17,424 combined choices per seed or 52,272 in total, without finding a valid 37. The later stochastic rank block/transpose search is diagnostic rather than an exhaustive statement for any incidence type. Its complete process summary is:

```text
END trials 69412291 accepted 3509125 block offers 5777462 finite swaps 52272 epochs 5781 best 2 new local 36 0 elapsed 150
```

All stored 37-cell diagnostics are checked directly by [verify_windows.py](verify_windows.py) before counting them as arrangements. See [replay.audit.json](replay.audit.json) and [overlap-caps.json](overlap-caps.json) for the exact completed shell and overlapping-phase records. Unfinished shells and PB UNKNOWN results are not used in the overlap caps. Continue with new geometry, a wider radius explicitly anchored to the checked windows, or the fresh peer boundary/profile proofs; do not re-run the three already closed native windows solely under a new seed.
