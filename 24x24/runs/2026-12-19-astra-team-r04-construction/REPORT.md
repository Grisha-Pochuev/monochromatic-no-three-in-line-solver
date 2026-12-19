# 24 × 24 construction R04: cross-parent modular skeletons

The board remains open at 36 or 37. This is a new conditional constructive method, not the formal diagonal or boundary splitting assigned to neighbouring lanes. It does not re-prove a fixed X,Y,S,D tuple. R03 remains immutable once complete. Only one low-priority native CPU is used, after R03's queue genuinely ends.

## Why modular fragments may be joined exactly

On the even-colour board, `u=(x+y)/2` and `v=(x-y)/2` are integer coordinates. The four residue classes `(u mod 2,v mod 2)` each contain 72 cells. On any line with at least two integer points, every integer point is the initial one plus an integer multiple of a primitive integral vector. The primitive vector has a nonzero residue modulo two, and its multiples modulo two have only two possibilities. Thus a line cannot meet three of the four residue classes. To validate a proposed arrangement, one can equivalently check four internal fragments and their six pairwise unions. This is not a relaxation of the all-line geometry.

Given two fragments from compatible (not necessarily identical) checked 36-point arrangements, freeze **all** selections and non-selections in those two residue classes. Rebuild the other two residue classes exactly, normally changing several points rather than searching a narrow radius around one 36. A secondary quota allows retaining only one class if the pair queue stops yielding useful exact trees. The fragments and fixed shapes are deduplicated under the four even-colour board isometries. These skeletons are not a complete cover of 37-point arrangements.

The solver uses all line-induced exact exclusions, and prunes via the Cohen integer budget, the sum of residual rectangular/diagonal capacities, and the sum of class-wise capacity bounds. Every exact feasible completion of the selected skeleton is in its include/exclude tree. Simultaneously having both even corners is excluded by the earlier verified corner theorem; the independent PB checker does **not** rely on this cut or the budget and can certify conditional impossibility directly from all 3,519 lines. A node or wall limit produces UNKNOWN. Native EXHAUSTED is reported separately from an independent concordant check, and neither is a global exclusion.

Replay and pinned inputs: [REPLAY.md](REPLAY.md). Before any wider claim verify all 7,770 exact determinants independently. No remote commit is made by this lane.

## Final checked scope · 2026-12-19T17:57:46Z

No all-line 37 was found and no new inequivalent 36 was produced. The global interval remains **36–37** unless a separate all-line witness or full cover is independently established. The first job actually started at 17:49:08 UTC, after the last R03 task was closed. There was one low-priority native compute lane throughout.

- Pilot: 3 distinct 36 sets, 12 direct four-part joins, maximum 36; 31 skeletons, 26 native EXHAUSTED, 5 capped. Independent replay agreed on 11 of the 12 tested, the other timed out.
- Expanded bank: 7 distinct checked older seeds. The direct join examined 28 mutually compatible four-part tuples, maximum 36 and no new inequivalent 36. 26 previously exhausted scopes were skipped; 37 of the 46 ensuing checks exhausted, nine capped. Independent 24 UNSAT/2 timeout.
- For the relaxation seed stage only internally valid residues were kept: 184 full-class and 260 single-deletion fragments not already in the bank. 199 new fixed masks/point sets were checked, 142 native EXHAUSTED, 57 capped. The independent all-lines solver agreed on 24 of 26 tested.
- Deeper pass: skipped all 205 native-exhausted scopes, and revisited the 66 remaining **single-class** scopes only; 26 further exact native exhaustions and 40 still UNKNOWN. None of its 12 single-class independent replays concluded. The cumulative native tree counter is 30,713,188 nodes, which includes the deep revisits; this is not the number of cases.

After deduplication: **271 distinct modular skeletons**, **231 native EXHAUSTED**. The completion audit independently confirmed **133 of 133** exhausted two-class skeletons directly on all 3,519 geometric constraints, without relying on the native weighted bound or corner cuts. Only results with both implementations agreeing are exposed as continuation no-goods: **133** canonical full fixed modular patterns expand under the even-colour board isometries to **510** guarded clauses. These are not counts of excluded S/D words, boundary frames, or globally infeasible boards. Do not apply a clause at target 36 or to the wrong orientation/colour. The 40 unfinished one-class slots are not exclusions.

Exact materialization and replay steps are in [REPLAY.md](REPLAY.md). `merged.audit.json` binds and counts the full conditional results; `nogoods.audit.json` verifies the continuation clause count. Follow-on design: combine the strongest fresh peer boundary constraints with these independently corroborated modular clauses in a new wide search, never treating this finite modular sample as a global cover.
