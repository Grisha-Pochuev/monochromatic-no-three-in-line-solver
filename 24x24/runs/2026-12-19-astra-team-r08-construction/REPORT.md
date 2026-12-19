# 24 × 24 construction R08: exact shell d=10 only, with joint packing

R07 already settled d=0 through 9 around this 37-cell anchor. Those shells are **not run again**. R08 asks only whether replacing **exactly ten** cells yields a valid 37. The earlier global interval is **36–37**. This experiment is unrelated to peers' boundary-class trees.

An exterior point gives conflict edges between pairs of original points. An exterior pair can force base points to be deleted. In addition, both known disjoint original bad triples must lose a vertex. For a fixed exterior set, let F include mandatory deletions. A vertex whose current degree exceeds the remaining budget is also forced. A lower bound on additional deletions is the number of unhit triples plus the size of any disjoint matching of conflict edges **outside** their union. The reserved triples and matched edges require distinct deletions. Two deterministic greedy matchings are computed as lower bounds, never assumed maximum. The exact fallback covers all remaining conflict edges while deliberately hitting both triples.

The graph-local cache is exact: it is cleared logically when the edge set changes, and its key comprises the entire live vertex mask and remaining deletion budget. A hash hit is used only when both the key and immutable graph epoch match; collisions are misses. Positive answers needing actual coordinates use uncached exact reconstruction.

The exterior search partitions by **least exterior point** in lexicographic board order. Every ten-element exterior set has exactly one least point. PRUNED means the root lacks a compatible continuation of at least nine cells or cannot meet the exact initial deletion requirement; EXHAUSTED means its subtree actually ended. An UNKNOWN or unentered segment is not counted.

## Checked end state · 2026-12-19T19:03:27Z

The small exact test covered **9,598** graph/budget cases against literal brute force and 56 fixture subset partitions. The production solve covered exactly d=10 only. Source pins and counted evidence are in [replay.audit.json](replay.audit.json).

The packed, exterior-first solver independently resolved canonical first indices **0 through 250** (251/251). The underlying prefixes made 67,698,402 sound joint-packing rejections and 572,254 graph-local cache hits, excluding presolve. All 251 indices completed before the time limit, so no indices remained for the complementary verifier.

One exterior-first mathematical implementation completed the **entire d=10 shell**. Its joint cut, cache and prefix partition passed the independent small fixtures. The pre-authorised complementary deletion-first engine was **not run**, because there was no uncovered shard; this is not two full methods verifying d=10. Together with R07, any actual 37 meets this anchor or a board isometry in at most **26** cells. No valid 37 was found, and **36–37** remains the global interval. Continuation for this anchor begins at d=11.
