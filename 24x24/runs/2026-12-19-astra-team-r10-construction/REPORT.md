# R10 — exact split by the second exterior point, first index 19 closed

Scope: **exactly eleven replacements** about the pinned even-colour 37-point away anchor. Coordinates are zero-based. The first exterior index is fixed to **19 = (1,23)** in the lexicographically ordered 251-point even-colour complement. R09 had status UNKNOWN for this first index and certified no whole second-index parts. R10 did not run any other first index, any previously closed first branch, or any distance through ten.

All 231 second-index slots are now closed:

| Status | Count |
|---|---:|
| Full exact search exhausted | 220 |
| Exact pair feasibility gate | 1 |
| Fewer than nine cells available to complete the exterior set | 10 |
| UNKNOWN or unentered | 0 |

One low-priority process visited **461,849 exterior nodes**. The kernel reported 262,653,285 inexpensive recursive graph predicate calls including presolve, 139,543 triangle-packing rejections including presolve, and **21.0937 seconds**. The caps were 155 seconds total and 18 per second-index branch; no cap was reached. No valid set of 37 points was found.

## Why this covers the whole first index

Any strictly increasing 11-element exterior set with least index 19 has one and only one second least index in 20–250. After seeding with both points, every later exterior cell must exceed that second index. It must survive the exact compatibility tests for each fixed point and not make a triple with the two fixed points. Necessary pair feasibility is monotone: if the fixed additions already cannot be repaired with at most eleven deletions, later additions do not improve that feasibility. Removing one original point can be forced by an exterior pair; an original pair collinear with any exterior point must be covered by an original deletion. The inherited mode-2 exact graph search also enforces hitting both disjoint original forbidden triples and checks all exterior-only triples as further cells enter. This is the same verified repair predicate as R09, with a different exhaustive outer partition rather than a longer timeout.

The raw scope identity is
`sum_{j=20..250} binomial(250-j,9) = binomial(231,10) = 97,852,017,127,201,260`.
This counts possible exterior subsets *before* any pruning, not examples individually tested. The partition fixture enumerated 1,996 toy subsets across 344 toy second indices and independently reconstructed the intended domains with another determinant formulation. The graph-kernel oracle again passed 9,598 small graph/budget cases with explicit solutions as applicable. The Python verifier independently tested the exact cover gate for all 231 fixed pairs and reconstructed the tail cardinality for all 10 size-pruned branches. It has a separate full 7,770-determinant test for a purported witness. It audits scope and those screens; it is not a second solver traversal of all 220 exhausted search branches.

## Significance

R09 strictly covered 15 of 251 first-index shards. Adding precisely this one gives **16/251** for this anchor and distance. Remaining first indices: **1–3, 6, 20–250** (235). This does not close distance eleven, does not improve the prior proven overlap cap of 26, and does not close the global board. The global 24×24 maximum remains **36 or 37**. Continue only unclosed first indices and keep separate checkpoints for any timed-out second indices; see NEXT.md.
