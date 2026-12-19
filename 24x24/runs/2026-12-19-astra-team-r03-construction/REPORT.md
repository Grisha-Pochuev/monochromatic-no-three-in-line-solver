# 24 × 24 construction R03: global search with verified broad projection tables

17:20 UTC start. **The global interval remains 36–37.** R02 found three distinct valid 36s and exact restricted exclusions, without settling 37. This round does not repeat local neighborhoods, fixed fibres or any sibling exact proof tree. It assembles the three independently verified *necessary* sum/difference tables into one global Boolean model.

Pinned mathematical inputs: 1,374 no-corner/all-two profiles, 66 one-corner/all-two profiles and eight literal profiles for the normalized singleton (0,20), plus the 19 fully excluded R02 four-word profiles. See `inputs/manifest.json` for hashes and their distinct guards. The remaining singleton boundary positions are not filtered by any table that concerns (0,20). A profile missing from the applicable verified whitelist is excluded only within its guard. A profile still on a whitelist is not evidence that a valid configuration exists.

One low-priority native CPU. The model tests all geometric lines and favors a constructive outcome. A time limit is UNKNOWN, not a proof of 36; any 37 is independently checked by 7,770 exact determinants.


Actual first-stage solver initialization (17:21 UTC):

    START {"phase": "exact", "focus": "global", "line_constraints": 3519, "fixed_xysd_forbidden": 76, "seed": 20261337, "tables": {"no-corner": {"literal_rows": 5488, "decision_nodes": 3166}, "one0": {"literal_rows": 132, "decision_nodes": 280}, "one1": {"literal_rows": 132, "decision_nodes": 280}, "singleton20-0": {"literal_rows": 8, "decision_nodes": 73}, "singleton20-1": {"literal_rows": 8, "decision_nodes": 73}, "singleton20-2": {"literal_rows": 8, "decision_nodes": 73}, "singleton20-3": {"literal_rows": 8, "decision_nodes": 73}}}

### 17:30 UTC · first global solve timed out; independent constructive sequence continues
The exact 3,519-line model returned four cumulative UNKNOWN timeouts at 135.26, 270.27, 405.27 and 540.00 seconds, with zero complete models. This is not UNSAT and does not change the mathematical interval. The no-corner lazy phase started at 17:30:48 UTC only after release of that one CPU. It begins with 299 exact maximal-line constraints, all the appropriate verified S/D guards, and the 19 prior four-word exclusions. Candidate models must be checked on every slope; violated maximal lines then enter its model.

The optional final rectangle-walk stage is queued only after the lazy stage ends, and only if there is neither a verified 37 nor an UNSAT requiring audit. Its moves preserve X,Y or S,D, may cross previously seen four-word patterns, maintain at most two on the four direction families, and test membership in the verified no-corner S/D table. See [REPLAY.md](REPLAY.md). The working trace from neither solver is a complete new boundary proof.


### 17:40 UTC · two construction methods have distinct search neighborhoods

The lazy 480-second stage ended with 10 models, 489 inserted maximal lines, best 14 actual triples and no witness. The points are all of even parity with two on each edge, no corner; the best diagnostic has canonical boundary frame 4,578,467. It violates the omitted line family and is not a solution. In the first minute the rectangle walk improved that separate diagnostic to five violations. Independent direct evaluation of all 7,770 triples confirms that the five remain genuine; this is also not a valid 37. The walk can change X/Y and/or S/D and goes beyond the small fixed-profile moves from R02. These diagnostics do not improve on R02's best unrestricted heuristic two. The independently checked no-corner sibling supplied a fresh 1,365-word conservative necessary table for the subsequent min-cost flow stage.

### 17:49 UTC · finished; one new full fixed XYSD exclusion

R03 ran from 17:20 through 17:49:07 UTC, serially using one low-priority native compute lane. The global 3,519-line model returned UNKNOWN. The 480-second lazy model produced ten relaxed 37 arrangements and finished with 489 real line constraints. Its independently sampled best had 14 forbidden triples and was not a witness. State file and optional resume instructions are included.

The complete 300-second rectangle experiment attempted **495,863,101** moves (repetitions possible) over 14,018,816 iteration slots, of which 554,151 passed the complete move test and 177,588 were applied. It visited 11 S/D words and 6,187 distinct full XYSD words within this experiment. Most accepted moves (177,008 vs 580) preserved exact S/D. Five true forbidden triples remained in the best saved trial. Its exact full profile agrees with the previous R02 profile `progression/proj.profile.txt` under the allowed board isometries, so it was not re-solved and is not new proof coverage.

The 300-second alternative min-cost flow experiment filled all units of prescribed S,D in **2,143,787** attempts, but zero arrangements satisfied both X/Y capacities. This is diagnostic evidence against that constructive heuristic, not evidence that any diagonal profile is impossible. The 1,365 supplied broad roots were visited repeatedly in their deterministic shuffled order. Neither this heuristic timeout nor the rectangle diagnostic is a witness or global exclusion.

**New verified conditional exclusion:** the lazy phase's entirely fixed canonical XYSD tuple below was not among the 19 previous exact profiles. Its exact independent brancher exhausted **658,798 nodes** and **429,895 leaves**; a separate PB model covering all 3,519 geometric lines returned UNSAT in **6 seconds**. The all-two/no-corner frame key is 4,578,467. Exactly this full four-word tuple (and its geometric copies) is excluded, **not** the whole S/D root or boundary frame. The axes and line scopes are pinned in [inputs/manifest.json](inputs/manifest.json); see [the per-case ledger](final-exact/ledger.jsonl) for SHA-256 bindings and [REPLAY.md](REPLAY.md) for both implementations.

```text
222221012201201122222222
222222102122001211222222
001122222222222222222100
01022222222222222222200
```

**Global maximum remains 36 or 37.** Next: do not repeat fixed-profile verifications; use the checked conditional tuple and newer peer filters only in their documented scopes. A genuinely different round called R04 starts with compatible fragments from the four mod-two residue classes of the diagonal coordinate lattice and rebuilds one or two of them with the full all-slope constraints. R04 is not part of this completed archive.
