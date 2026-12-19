# 24×24 monochromatic no-three-in-line

**Open: the maximum is 36 or 37.** This is the one-colour checkerboard problem, not the unrestricted classical grid problem. Coordinates are zero-based. On this even board, reflecting a single coordinate exchanges colours, so the two maxima are equal.

[Max Cohen’s v1.1.0 release](https://github.com/cohenmax95/checkerboard-no-three-in-line-n24/releases/tag/v1.1.0) gives a valid 36-point construction and a rational upper bound below 38. It also excludes all but ten normalized single-point boundary positions and the family with two points on every boundary from the 37-point search.

## Checked runs

- [2026-12-19, first Astra pass](runs/2026-12-19-astra-first-pass/): two independent branches. The construction branch found additional valid 36-point arrangements but no 37-point witness. The upper-bound branch ruled out the normalized single-point left boundary at `(0,2)` and separately excluded simultaneous use of both corners of the chosen colour.
- Earlier search scripts and run markers are kept alongside this README. A completed workflow without retained evidence does not establish an exclusion.

## Continue here

1. **Upper bound:** Check only the nine other normalized single-point left-boundary positions or the remaining all-sides-at-two family; omit the two-corner branch. The next suggested single-point position is `(0,20)`.
2. **Construction:** Seek a substantially different asymmetric 37-point configuration. Reuse the saved coordinates as controls, not as evidence that 37 is impossible. Validate any candidate by exact integer determinants for all 7,770 triples.
3. At the end of each run, commit the verified results, tested scope, reproduction commands and checkpoint. Mark timeouts as unresolved and do not claim an exact maximum unless both sides are checked.
