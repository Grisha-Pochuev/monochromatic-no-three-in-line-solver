# Fixed 112-point pool: seven-point hitting list

The full board is still **36–37**. Even the fixed union of all four published 36-point witnesses remains unresolved. In this **112-point union only**, every possible 37-point set must include at least one of:

`(0,10), (13,3), (10,2), (10,4), (8,6), (13,1), (4,18)`.

The all-seven-absent branch is completely covered by 169 checked leaves. Each weight certifies an integer line, singleton, or pairwise-conflict-clique capacity after accounting for the fixed selected points. The simplex proposes weights but is not part of the proof checker. The checker verifies the partition and all integer inequalities. The proposal generator can use overlap cuts; the 169 checked leaves use none and are rejected by the validator if any certificate weight depends on such a cut. This does not exclude other orientations.

## Seven single-point extensions

The preceding [triple-union certificate](../2026-12-20-fixed-triple-unions/REPORT.md) covers the branch in which the named point is absent. Keeping exactly the named extra point in the candidate pool and checking the selected branch proves maximum 36 for these seven pools. Other one-point extensions are not ruled out here.

| Omitted witness from triple | Extra candidate | Checked upper bound when selected |
| --- | --- | ---: |
| Cohen | (3,7) | 36.812718 |
| Cohen | (5,21) | 36.665333 |
| Cohen | (13,15) | 36.692068 |
| Cohen | (16,10) | 36.977490 |
| Rotated crop | (2,8) | 36.932491 |
| Rotated crop | (3,3) | 36.757154 |
| Stochastic | (20,12) | 36.973471 |

## Replay and next step

Download the same four [pinned coordinate inputs, in the same order](../2026-12-20-fixed-triple-unions/REPORT.md). Run:

```sh
node hitting.mjs construction_p0_36.json flammen19-crop-36.txt flammen18-rotated-36.txt stochastic-36.txt
EXTENSIONS_ONLY=1 node hitting.mjs construction_p0_36.json flammen19-crop-36.txt flammen18-rotated-36.txt stochastic-36.txt
```

The first command must report 169 exact leaves, and the second must reproduce the seven bounds. If continuing this fixed-pool search, split on the first present member of the hitting list, fixing earlier members absent for a disjoint cover. Do not retry the all-seven-absent branch. No complete result for any of the other branches is claimed.
