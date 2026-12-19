# 24 × 24 construction R05: independently audited guarded global model

**Board still open at 36 or 37.** R03 and R04 are complete and published separately. This round does not repeat the fixed-fibre or fixed-modular exact trees. It combines independent necessary conditions in a single deliberately conservative 37-target solver and asks first for an actual construction.

Verified scopes are pinned, not inferred from timeout logs.

| Source | Filter | Guard in this round |
|---|---:|---|
| No-corner surviving S,D list | 1,357 words | Exactly two on every edge; no corner; even; 37. S and D each normalize against their reverse. |
| One-corner surviving S,D list | 59 words | Exactly two on every edge; exactly one selected even corner; even; 37. Normalize the chosen corner and D only. |
| The y=20 surviving S,D | literal rows 45, 47, 83 | Left edge singleton exactly (0,20); the other edges each two; even; 37, with consistent board rotations/transposes. No inheritance to other singleton positions. |
| Refuted four-projection tuples | 20 canonical full XYSD | Full simultaneous equality of all four words, even, 37; symmetries only. |
| R04 certified modular patterns | 133 canonical, 510 literal clauses | Fixed full selections and non-selections in the indicated two residue classes; even; 37. |
| BDD and 4-point boundary exclusions | 20,432 internal nodes and 280 quads | Exactly two on every edge; no even corner; even; 37, and never an alternative boundary class. |

These whitelists are *necessary* only; known proof removals from the snapshots need not cover all pending cases, which remain permissive. The actual run uses one low-priority thread after R04 completion, no external infrastructure. Audits of BDD semantics and guard placement precede both stages. A timeout does not exclude any branch. An exact-solver UNSAT would still need independent handling before any whole-board claim. Any proposed 37 must pass all 7,770 exact determinants.

## Checked end state · 2026-12-19T18:10:39Z

The guard audit verified 16,384 literal and padding frame cases directly against the source bitset, and all 847,000 possible frame completions of the 280 four-cell exclusions. Its 48 Boolean truth assignments checked guarded pair-index polarity and BDD node semantics. An initial reader preflight flagged pair ordering on two reversed sides; the dictionary uses unordered pairs in its final audited form. No solver ran using the failed preflight.

The exact global solver and following restricted constructive solver shared one low-priority native lane and were not overlapped. Bounds remain **36–37** unless an independently validated actual 37 (coordinates below in that event) or a global verified upper proof is produced.
- **global**: 240.007 seconds, 3 UNKNOWN slices, 0 provisional models, 3519 active true lines. No all-line witness or UNSAT proof in that phase.
- **lazy**: 240.003 seconds, 2 UNKNOWN slices, 2 provisional models, 336 active true lines. Best diagnostic has 31 genuine forbidden triples (all 7,770 checked). No all-line witness or UNSAT proof in that phase.

One wholly new exact fixed XYSD diagnostic, boundary key `3266699`, was independently rerun. Native status: `EXHAUSTED nodes 217889 leaves 137708 forced 622064 seconds 0.401625`. The separate PB result agrees with exact exhaustion. This scopes the result to the complete four-word tuple in the ledger, not the whole S/D root or any boundary class.

The full frozen assumptions and their checksums live in [inputs/manifest.json](inputs/manifest.json); keep them separate from any later, stronger sibling findings. Reuse the strictly checked scope in a new run rather than treating the two timed stages as an exclusion. The logs and saved actual line IDs are continuation inputs, not a complete global tree.
