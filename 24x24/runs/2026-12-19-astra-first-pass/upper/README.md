# First exact upper-bound pass on the 24×24 checkerboard

This concerns the **monochromatic** no-three-in-line problem. Each cell has
integer coordinates `0,…,23`; choose one checkerboard colour and place no more
than two points on any straight line, including lines of slopes other than
0, ±1, and infinity. We work with `(x+y) mod 2 = 0`; reflecting
`x ↦ 23−x` transfers every statement to the other colour.

**The maximum is still either 36 or 37.** The interval and starting boundary
reduction are due to [Max Cohen][cohen]; this run adds three structural
exclusions for a hypothetical set of 37 points:

1. **The normalized unique singleton edge cannot be `x=0` with its only
   point `(0,2)`.** This excludes all 55 possible pairs on the bottom edge.
   Exactly 19 pairs are removed by the initial integer bound and propagation,
   8 by individual linear bounds, 7 by short branching trees, and 21 by
   native proof trees with 50,849,331 events in total.
2. **The two corners of the chosen colour cannot both be selected.**
   Their point-slacks sum to 128, and even one undersaturated edge costs
   80 more than the remaining budget permits. All edges must therefore be
   saturated. The 14,641 original frames reduce to 1,599 frames in 423
   orbits after the price/filter step. Integer bounds rule out 421 orbits;
   two independently checked three-node trees rule out the last two.
3. **If `(0,0)` and `(0,22)` are selected, the second point on the edge
   `y=0` cannot be `(b,0)` for `b∈{2,4,20,22}`.** Their combined
   point-slack is 124, so every edge must hold two points, and the opposite
   corner cannot be selected. Of the 33,275 complete boundary frames in this
   family, 26,273 are excluded by exact projection bounds and 5,917 by
   additional integral linear cuts. There remain 1,085 **unexcluded frames**,
   not 37-point constructions. Verified counterparts by symmetry apply.

**Still open after this run:** the all-two boundary family with zero or one
selected corner, and the nine normalized singleton profiles below. These
counts are of possible unordered pairs on `y=0` that this run does not
exclude, out of 55 for each fixed `y`.

| Singleton `(0,y)` | Bottom pairs not excluded |
|---:|---:|
| 2 | 0 |
| 4 | 36 |
| 6, 8, 10, 12, 14, 16, 18 | 50 each |
| 20 | 35 |

### Audit

Requirements: Python 3.10+ and GCC 11+ with libstdc++ (`g++` by default).
No network, Python packages, SAT solver, or LP solver is needed. Do not run
Python with `-O`, which disables assertions. Run in this directory:

~~~sh
python3 -B replay_all.py --fast
python3 -B replay_all.py
~~~

`--fast` checks the baseline witness and bounds, both-corner exclusion,
the entire extra edge-family table, all small singleton certificates, and
one bundled native proof; it **does not** alone prove the `(0,2)` exclusion.
The default command verifies all 21 native proofs, rebuilding the 20 omitted
streams deterministically in a temporary directory, one after another.
Their raw SHA-256 digests and event/leaf counts are recorded in
[`manifest.json`](manifest.json). Finite case proof generation and checking
may take many minutes on a single core. If already holding emitted proofs,
pass `--proof-dir /path/to/proofs` for direct verification of
`<key>.proof.gz` files rather than regenerating. Each verified stream is
checked by a separate exact C++ reader: required children must all be
present; terminal contradictions must check; the stream must end exactly.
For a technical account and audit limits see [the run log](RUN_LOG.md).

### Upstream baseline and licensing

The [July 2026 base calculation][cohen] gives the 36-point witness and
upper bound 37. Its [boundary reduction][reduction] certifies the absence of
empty edges and gives the ten original singleton profiles; we cite that
reduction rather than rehosting its multi-gigabyte DRAT forest. The
`(0,2)` exclusion and both-corner/extra edge theorems use only the upstream
small weight table, not the DRAT forest. The upstream data reproduced here
under its original [MIT notice](Cohen-LICENSE.txt) are
[`dual_certificates.json`][weights] and [the even-colour 36-point witness][36],
renamed locally to `Cohen-36.json`. All case records and the replay code in
this directory were produced for this run.

[cohen]: https://github.com/cohenmax95/checkerboard-no-three-in-line-n24/tree/d58f141730751262335cebf8cf9e3b673a9239c0
[reduction]: https://github.com/cohenmax95/checkerboard-no-three-in-line-n24/blob/d58f141730751262335cebf8cf9e3b673a9239c0/BOUNDARY_REDUCTION.md
[weights]: https://github.com/cohenmax95/checkerboard-no-three-in-line-n24/blob/d58f141730751262335cebf8cf9e3b673a9239c0/dual_certificates.json
[36]: https://github.com/cohenmax95/checkerboard-no-three-in-line-n24/blob/d58f141730751262335cebf8cf9e3b673a9239c0/construction_p0_36.json
