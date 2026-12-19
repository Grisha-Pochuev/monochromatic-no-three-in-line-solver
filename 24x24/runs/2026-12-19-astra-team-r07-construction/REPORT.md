# 24 × 24 construction R07: exact hit-set repair of a genuinely new two-triple anchor

The global maximum remains 36 or 37 unless an actual construction or whole-board exclusion is verified. R06 is already closed and archived. Its 37-cell rank trial, and two other two-triple R02 trials, retain 36 cells of one of the R06 36 bases. Rechecking up to nine replacements about those trials is covered by the R06 native windows. The distinct historical randomized R01 near hit used here was previously only a heuristic *output*, not the centre of a completed window. See the R01 directional-away trace and the independently audited R01/R06 overlaps frozen in [anchor.audit.json](anchor.audit.json). This anchor has at most 11 common cells with any of the seven tested R01/R06 base orbits; even nine replacements do not reach those previously excluded windows. The stronger old overlap cuts are therefore not needed as pruners here.

The literal [centre](away-37.txt) has exactly two collinear triples on the complete list of 7,770 triples:
```text
(0,16) (1,15) (7,9)
(20,10) (21,7) (22,4)
```
They are disjoint, and the nine possible initial two-cell hit sets are determined by taking one from each. The native solver partitions each shell uniquely by the **first** deleted vertex in each triple. Every retained-earlier point in that triple is forced present; this makes all nine cases disjoint, even when a solution deletes several original points in either triple. The remaining deletions are freely chosen. Every passed leaf is completed using all retained-plus-exterior pairs, exterior pairs with a retained collinear point, and exterior-only triple checks. The independent solver reverses the order, selecting exterior points and using exact bounded vertex cover of the forced base-pruning pairs, while explicitly enforcing both original triples' hits.

One CPU, successive phases only, no Actions. Exceptions and limits are not exclusions. Even a completely exhausted local sphere does not prove that a different 37 configuration globally does not exist.

## Checked end state · 2026-12-19T18:27:19Z

The deletion-first engine completed shells through **d=9**, with **52,436,952** deletion masks that hit both original triples. Every completed shell matched its independently calculated count exactly. The outside-first vertex-cover engine completed through **d=9**; it branches in the reverse order, not over the deletion masks.
No valid size-37 arrangement found. The two independent counters together rule out every board within **9 replacements** of this particular rejected 37-point anchor and its geometric copies. Thus any valid 37 must meet a copy of this anchor in at most **27 cells**. This does not shrink the 36–37 global interval, does not exclude other 37-centres' neighborhoods, and is not an exclusion of a whole boundary or S/D class.

An incomplete shell remains unconfirmed and is not included in the independent radius. The continuation point is the first unconfirmed replacement count, with both logs and exact shell verification in [replay.audit.json](replay.audit.json). Do not restart the already checked small shells as a new search.
