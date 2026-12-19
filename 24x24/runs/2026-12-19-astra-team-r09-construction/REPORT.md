# R09 — exact d=11 pilot and bounded production

This round considered exactly eleven replacements around the pinned even-colour 37-point away anchor. R07 already excludes d≤9 and R08 excludes d=10; neither search is repeated. The anchor contains two disjoint forbidden collinear triples. Each possible size-37 replacement with eleven additions belongs to the unique shard indexed by the least exterior cell in the lexicographically ordered 251-point even-colour complement. Coordinates are zero-based.

The cloud reset erased the original A/B logs. This archive stores a fresh exact replay of those four completed indices with the reconstructed kernel. The four counts matched the previously recorded integer node counts. They are recovered evidence, not doubled search coverage. The historical relative timings were not recovered as primary logs and are not relied upon. The subsequently authorized one-CPU production lasted **293 seconds** wall and covered only previously untested ranges. Nothing from the interrupted pre-reset attempt is credited.

| Least index | Point | Scope | Status | Exterior nodes | Branch seconds |
|---:|:---:|:---|:---|---:|---:|
| 0 | (0, 0) | production-early | EXHAUSTED | 443,030 | 24.067 |
| 1 | (0, 2) | production-early | UNKNOWN | 275,818 | 15.918 |
| 4 | (0, 10) | restored-4-5 | EXHAUSTED | 144,182 | 9.644 |
| 5 | (0, 12) | restored-4-5 | EXHAUSTED | 93,281 | 5.176 |
| 6 | (0, 14) | production-six | UNKNOWN | 576,512 | 33.047 |
| 7 | (0, 18) | restored-7 | EXHAUSTED | 58,480 | 3.027 |
| 8 | (0, 20) | production-eight | EXHAUSTED | 538,022 | 30.441 |
| 9 | (0, 22) | restored-9 | EXHAUSTED | 131,176 | 6.228 |
| 10 | (1, 1) | production-late | EXHAUSTED | 317,450 | 12.343 |
| 11 | (1, 3) | production-late | EXHAUSTED | 1,159,814 | 46.630 |
| 12 | (1, 5) | production-late | EXHAUSTED | 409,540 | 16.545 |
| 13 | (1, 7) | production-late | EXHAUSTED | 753,521 | 30.629 |
| 14 | (1, 9) | production-late | EXHAUSTED | 98,932 | 5.152 |
| 15 | (1, 11) | production-late | EXHAUSTED | 235,614 | 10.510 |
| 16 | (1, 17) | production-late | EXHAUSTED | 580,405 | 26.165 |
| 17 | (1, 19) | production-late | EXHAUSTED | 608,812 | 24.880 |
| 18 | (1, 21) | production-late | EXHAUSTED | 425,634 | 16.279 |
| 19 | (1, 23) | production-late | UNKNOWN | 14,182 | 0.875 |

**Fifteen of 251** first-exterior shards are exactly exhausted. Four are recovered pilot evidence (4, 5, 7, 9; 427,119 nodes), and **eleven are new production** (0, 8, 10–18; 5,570,774 nodes for exhausted shards). Production visited 6,437,286 nodes including incomplete work. Shards **1, 6, 19** are UNKNOWN. Shards **2, 3, 20–250** were not entered. The remaining set is **236** shards; it is not an interval of globally impossible points. No valid set of 37 was found, there is no completed d=11 exclusion, and the previous overlap cap of at most 26 against the away anchor is unchanged. The global 24×24 maximum remains **36 or 37**.

## Exactness and continuation

For a fixed added exterior set, each original point collinear with any pair of new points is a forced deletion. Each original pair collinear with any new point is a conflict-graph edge. Exterior-only triples are rejected by exact determinants, while each of the two remaining original forbidden triples must be hit. The exact graph-plus-two-triples predicate is monotone as exterior points are added. Whenever necessary, a feasible smaller deletion set can be padded to size eleven without introducing a triple.

In the cover graph, each disjoint K3 contributes two deletions and each packed edge contributes one. Forced vertices and original reserved triples are separate from that packing. A graph K3 is three pair conflicts, not itself one of the original forbidden geometric triples. Mode 2 conditionally combines the packing with exact over-budget degree and leaf-neighbour reductions, after hitting the original triples. Cache keys are exact, and each graph uses a fresh epoch. Small independent direct-mask checks verified 9,598 graph/budget cases including explicit solutions and 2,000 lower bounds. The independent Python auditor verifies the exact current input pins, determinants, example packing, shard attribution, completed-log markers and any actual witness, not a second solver traversal of every production branch.

See [REPLAY.md](REPLAY.md), [NEXT.md](NEXT.md), [windows.tsv](windows.tsv), and [production.audit.json](production.audit.json). Scope is only d=11 around this anchor, never any of the team's independent global boundary classes.
