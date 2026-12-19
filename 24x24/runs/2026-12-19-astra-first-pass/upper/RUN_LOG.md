# Run log — 2026-12-19, upper bound

1. Confirmed the upstream 24×24 question: it asks whether 37 one-colour
   points are possible. Upstream 23×23 is already solved and was not
   re-searched here. The exact 24×24 boundary setup uses the fixed upstream
   weight input `dual_certificates.json`; the known 36-point construction
   was checked on all 7,140 triples.
2. The proof uses the budget `8046−37·213=165`.
   Every cell has nonnegative excess coverage `coverage−213`, every
   certificate line may contain at most two points, and each unfilled
   slot of a weighted line costs its line weight. Every boundary line
   weighs 80. For a singleton `(0,2)` the point-slack is 30. A second
   deficient edge would cost at least `30+80+80=190`, which makes the
   branch statement standalone. The same deduction applies to `y=12,20`;
   the other singleton starting profiles use the cited boundary reduction.
3. For each fixed bottom-edge pair, integer duals prove upper bounds or
   force point/line decisions without relying on numerical thresholds.
   Candidate dual weights were initially proposed by HiGHS, but both
   verification paths use exact arithmetic only. Whenever a branch is
   needed, both binary decisions or **all** possibilities for an exact line
   occupancy are covered. The singleton checker enumerates all 3,519
   maximal lines of length ≥3 independently by primitive steps.
   The native check reconstructs collinearity by integral determinants and
   uses an algebraically recentered expression for the line and vertex
   weights, independent of the generator's slot-sum code. It rejects a
   truncated proof, an extra terminal record, or any unchecked child.
   The strengthened-box inputs are valid only after the standalone
   `bridge24.py` consistency check.
4. For fixed boundary frames, prune all interior points on lines already
   meeting the frame in two points. For one projection family, minimize
   the sum of residual point-slacks plus that family's line-deficiencies
   while taking precisely the number of interior points still needed.
   For the other three projection families, add independent lower bounds
   on deficits from the number of still available points. Both-corner
   audit derives permissible points from primitive directions and uses
   dynamic programming rather than the search's sorted margin rule.
   The extra-edge audit independently rebuilds all 33,275 frames and checks
   every surviving linear certificate in a separate C++ reader.
5. Result: 21 native streams of the `(0,2)` exclusion were independently
   replayed against their recorded inputs in the originating run. For
   details per stream, see the event counts, leaf counts, and hashes in
   `manifest.json`. One representative stream is distributed directly
   with the other 20 reconstructible. All non-native proof tables are
   distributed in full. `FAST-REPLAY.txt` records the release-side smoke
   check, not a second replay of all 21 streams. The two additional
   all-two branch audits are complete only for their exact stated
   hypotheses. Neither a solver timeout nor a relaxation surviving the
   cuts counts as a mathematical solution.

## File map

- `verify24.py`, `corner_verify.py`, `audit24.cpp`,
  `far_screen_ind.cpp`, `far_cuts_ind.cpp`: local exact checkers.
- `replay_all.py`, `far_replay.py`: replay entry points.
- `exact24.cpp`: finite native proof-stream generator.
- `profile*.json.gz`, `branch*.json.gz`, `tree-*.json.gz`:
  provided small singleton proof records.
- `linear-*.in`, `strong-*.in`: inputs for generating exact native
  proof streams; `manifest.json` identifies input and expected proof bytes.
- `two-corners.json.gz`, `far-edge.json.gz`: all supplied proof records
  for the two specialized all-two subfamilies.
