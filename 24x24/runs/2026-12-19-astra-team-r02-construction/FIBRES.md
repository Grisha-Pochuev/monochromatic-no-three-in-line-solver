# Exact exclusions of three fixed four-direction profiles

These results concern three exact signatures, not complete boundary frames, diagonal families, or the whole 24 × 24 board. A profile holds the complete occupancies of all rows, columns, sum diagonals and difference diagonals fixed. **No individual point is held fixed.** All three inputs have 37 even cells and respect those four direction families, but each contains forbidden triples on other slopes. The entire profile nevertheless could have contained a different valid set of 37; this is what was tested.

| Input | Bad triples in input | Independent PB | Exhaustive native nodes |
| --- | ---: | --- | ---: |
| `progression/proj.profile.txt` | 5 | UNSAT in 17 s | 2,023,206 |
| `progression/proj2.profile.txt` | 8 | UNSAT in 15 s | 1,909,483 |
| `progression/lazy/best-trial.txt` | 19 | UNSAT in 27 s | 2,602,959 |

All three canonical four-word tuples are distinct under the four even-colour-preserving board symmetries; the exact non-corner frame keys are 4808640, 3598366 and 1066681. The accompanying [fibre-ledger.json](fibre-ledger.json) binds the three inputs, profile words and both solver logs by digest. Replay:

```sh
python3 -B fibre_ledger.py
mkdir -p replay
g++ -O3 -std=c++17 fibre.cpp -o replay/fibre
replay/fibre progression/proj.profile.txt 45 replay/profile1-witness.txt
replay/fibre progression/proj2.profile.txt 45 replay/profile2-witness.txt
replay/fibre progression/lazy/best-trial.txt 45 replay/profile3-witness.txt
```

An `UNKNOWN` on a slower machine does not equal exhaustion. Each native run originally returned `EXHAUSTED`, with no machine time limit triggered.

The native solver is independent of the pseudo-Boolean encoding. It precomputes forbidden third cells using integer determinants of every pair of even cells. If a direction line needs more cells than remain available, the branch fails. If it needs every available cell, these are forced; otherwise it branches on **every** one- or two-element selection required by a line, and excludes all other cells on that line for the corresponding child. All choices of a valid continuation are therefore included in exactly one child of each branching line. A candidate is rejected only for two opposite corners (already ruled out for any 37 in the first-pass upper report), an exceeded or unreachable required line occupancy, an existing collinear pair-and-third conflict, or inadequate remaining cardinality. A terminal 37 is independently checked by determinants too.

The second solver receives the same four counted profiles, all 3,519 maximal-line constraints, and no fixed cells. For exact commands use `lazy_pb.py --start 2 --profile <input> --hint <input>` with seeds 20261228, 20261229 and 20261230 and separate output folders. The strict replayable result here is the **restricted** native exhaustive search plus an agreement check with an independently formulated PB solver. A saved SMT-LIB file, if generated during replay, is not a standalone proof object. No other profile is excluded. In particular removing any one of these profile keys from a larger diagonal-root ledger does not close that root.
