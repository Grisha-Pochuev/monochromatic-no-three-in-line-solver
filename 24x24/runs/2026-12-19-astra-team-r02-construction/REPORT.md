# 24 × 24 construction branch, round 2

**19 Dec 2026, begun 16:00 UTC. Status: open, 36–37.**

Pinned input: this repository at `67517fff38e14f32f198bc2acbe5d8947bb6625c`. Read `24x24/runs/JOURNAL.md`, the first-pass construction and upper reports, and the historical SAT37 + CP-SAT driver sources. The other active branches partition boundary profiles; we seek a constructive witness, not a proof over those same profiles. Existing 36s are replay controls, not evidence against a distant 37. The exact small-neighbourhood, union-two and affine ≥32 exclusions from the first pass will not be rerun.

One low-priority native CPU; no Actions or outside submissions. Initial method: start from randomized satisfying four-direction profiles, then search full-grid 37 sets with dynamic line weights, multi-point ejections and exact large-neighbourhood repair. Complement it with a single-threaded global SAT/PB feasibility pass if an available local solver supports reliable checkpointing. Every candidate must pass an independent all-triples verifier (7,770 determinants). A timeout or nonzero conflict is not a solution. Later entries give exact parameters, scope, limit and how to resume.


### 16:07 UTC · first production checkpoint
- The initial preflight was interrupted to remove an out-of-range lookup for a geometrically unreachable diagonal index. Treat its output as rejected diagnostic data. The corrected build reports the expected denominator-213 line-weight total, 4,023.
- Independent verifier checked the current best corrected trial: 37 distinct even cells, 7,770 integer determinants, exactly three collinear triples. **Rejected.** Its four boundaries each have two points, no corner is used. Its largest overlaps with the four first-pass 36-point controls (allowing all board isometries) are 9, 10, 8 and 11. The trial is a distant approximate configuration, not a local move from those controls.
- At 180.018 seconds corrected search: 16,272,384 transition attempts, 771 restarts, 47 repair attempts, 40 visited repair nodes, 38 completed restricted repair trees and no capped tree. Some attempts reject before a branch because insufficient legal additions remain. No exhaustive global coverage follows.
- Consulted the coordinated sibling reports: `../2026-12-19-astra-team-r02-single-edge/REPORT.md` does the remaining normalized singletons; `../2026-12-19-astra-team-r02-one-corner/REPORT.md` gives the exact quarter-projection lower-bound allocation; `../2026-12-19-astra-team-r02-no-corner/REPORT.md` handles all-two without corners. The quarter-projection bound has been implemented in the later projection-trade phase; it is not retroactively included in the stage-one counts. The no-corner branch independently found both near-trial frames still in its exact projected sieve (canonical keys 3,439,082 and 2,549,547). Those frame IDs indicate potential roots only, not a completed 37-point configuration. Its branch will check the full roots; our fixed-fibre tests alter no other branch’s public claims.
- See `REPLAY.md` for the pinned inputs and sequential stages. Fixed fibres will keep one trial's projection profile while allowing every cell to change. Stage two starts only after the actual stage-one process closes or writes a verified hit.

### 16:13 UTC · completed first search and new minimal-exchange result
The corrected 600-second native run ended normally. Exactly 57,074,688 transition attempts, 168 calls to restricted large-neighbourhood repair, 179 actual repair-tree nodes, 135 completed such trees, 0 node-capped trees. The other sampled repairs failed before branching. The best 37-cell trial still has three forbidden triples (independent verifier). A further stage has been queued to start only after this exit.

New structural result: the smallest nontrivial exchange preserving all four projections is a **tilted square and its mirror**. The classification is exhaustive over 24 possible matchings and proves that there are precisely 2,420 unordered swaps of this size on each monochromatic 24-board, counting distinct literal positions. Verified by exact independent rational elimination and determinant/projected count checks. The remaining trade phase uses the full set, not just small-radius local edits. See `TRADES.md`. This is a result about moves, not a proof of the global maximum.

Reproduction preflight reconstructed all 13 input reference sets from the pinned candidate coordinates and attributed external inputs. Exact coordinate sets matched the originals, including the sorted first-pass witness files.

### 16:14 UTC · explicit 37-point witness in four directions only
The first lazy-PB model was preserved separately as [relaxation37-four-directions.txt](relaxation37-four-directions.txt). It has 37 distinct even-colour cells. Every row, column and ±1 diagonal contains at most two. This achieves the four-direction integer upper bound 37 from the existing integer cover. It is **not** an all-line witness: every one of its exact 24 other-slope violations is listed in [relaxation37-audit.json](relaxation37-audit.json). Run `python3 -B relaxation37_audit.py` to independently replay the cover, four projections, all 7,770 triples, and the frame normalization.

Boundary: **two on each edge, no corners**. In the coordinate order `x=0, x=23, y=0, y=23`, literal pairs are (6,10), (11,19), (4,16), (9,15). The canonical representative for the [no-corner branch](../2026-12-19-astra-team-r02-no-corner/REPORT.md) is the half-turn `(x,y) -> (23-x,23-y)`, giving pairs (4,12), (13,17), (8,14), (7,19) and its base-55 frame key **2,224,985** (literal key 3,367,679). This frame can be used as a stress test, not as evidence of a feasible all-line continuation.

### 16:25 UTC · lazy PB checkpoint, and a distinct valid 36
The first lazy-PB pass hit its 660-second limit at 15 four-direction-admissible models. It incorporated 430 maximal-line constraints, initially 91, out of 3,519. The best full geometric score in that pass was 19 forbidden triples; this is not UNSAT. The cumulative list in `progression/lazy/active.json` can be reused with `--resume`.

The next stage produced [new-36-witness.txt](new-36-witness.txt). All 7,140 determinants pass, along with distinctness, board and even colour. Compared over all isometries with the four main first-pass controls, its maximum overlaps are 9, 9, 8 and 10; the two one-point variants of Cohen both have overlap 9. This confirms it is not equivalent to any previously archived example here, not a claim of world priority. To reproduce the verification: `python3 -B verify_candidate.py new-36-witness.txt --size 36`.

The originating 37-cell trial still has two forbidden triples sharing (6,14). Deleting that one cell gives this valid 36. The trial is an all-two no-corner example with the previously shared canonical frame 3,439,082. It is not a valid 37. The active phase will continue, including other projection profiles and larger changes.

### 16:31 UTC · second distinct 36 and direct-extension check
The run discovered [second-new-36-witness.txt](second-new-36-witness.txt), with all 7,140 determinants passing independently. Its best overlaps with the four main previous controls are 6, 6, 7 and 8, and with the first new 36 in this run 7. Both new 36s were checked at every one of the 252 unused same-colour cells. In both cases the best single addition still creates exactly two collinear triples. Replay with `python3 -B direct_extension.py new-36-witness.txt second-new-36-witness.txt`.

The legal-in-four-directions checkpoint for this phase reached five forbidden triples outside those directions. This improves the lazy PB diagnostic best of 19 on that score, but does not solve the all-direction problem. The separate no-corner lane also independently located the first archived four-direction witness in a still-open projected profile; it does not infer a 37-point all-line witness from that fit.

### 16:36 UTC · twelve-minute trade phase complete
The first exact-template phase ended at 73,523,200 transitions. Of 679 sampled large repairs, 651 finite restricted trees were completely searched, 21 met their node budget, and seven failed before allocating a tree. The transition engine considered 35,033 square-trade calls, tested 4,719 feasible offers (offers can repeat), and accepted 56 trades, of which 37 improved the weighted objective. The maximum root eligibility after removing old cells was 154. Neither trade counts nor completed conditional trees cover the global search space.

All valid lower-bound files described above are independent of this phase's heuristic score. The best full candidate in this phase has two forbidden triples. The best candidate among four-direction-admissible starts has five other-slope violations. At this checkpoint the next method has loaded all 3,519 maximal geometric lines into the one-thread PB model; no full model or certificate yet.


### 16:46 UTC · full PB did not decide; exact small components, larger moves running
The full one-thread PB check included every maximal line (3,519) and kept the exact cardinality 37. Three time slices expired at 168, 336 and 504 cumulative seconds with zero full models. This is **UNKNOWN**, not UNSAT. The model seed and warm start were different from the first-pass historical SAT solution attempt and are documented in the sequential launcher.

For the archived explicit four-direction witness and the later five-conflict four-direction trial, independently exhausted the entire components under **all** 2,420 minimal exchanges. The two components have four and six arrangements, respectively; the best unrestricted collinearity counts remain 24 and 5. Their undirected edges number four and five. Replay:
```sh
python3 -B trade_component.py relaxation37-four-directions.txt progression/proj.profile.txt
```
See [progression/minimal-components.jsonl](progression/minimal-components.jsonl). This explains why further four-cell swaps within those profiles do not suffice. It does not characterize the much larger fixed-profile fibre.

The second trade phase has independently generated and checked 114,418 distinct six-cell exchanges made by composing two individually minimal exchanges and cancelling opposite signs, with no claims that this covers all possible six-cell moves. The active phase biases initial weights toward clean projections and permits these six-cell moves. A final sequential strategy will search exact small components with the composite moves, then 38-cell trials with a sacrificial cell, only if no earlier valid 37 appears.


### 16:57 UTC · three entire four-direction fibres excluded
All three tested profiles separately returned UNSAT in the full geometric PB encoding and EXHAUSTED in a distinct native integer brancher. The exact profile inputs, log digests and case boundaries are in [FIBRES.md](FIBRES.md) and [fibre-ledger.json](fibre-ledger.json). These are three profile exclusions, not three whole boundary-root exclusions. The native search exhausted 2,023,206, 1,909,483 and 2,602,959 nodes respectively. The second trade phase recorded 63,021,056 transitions and accepted 13 compound exchanges; its one 36 output was an already counted equivalent, not a third new construction.

The subsequent compound component attempt reached 984 (600 checked) from the five-conflict profile, and ended cause=state cap; it proves no full-component result. From the eight-conflict trial it exhausted a seven-arrangement component. The separate 38-to-37 stage remains in progress.

### 17:00 UTC · first-hour handoff, search remains active
No valid 37-point arrangement and no global exclusion of 37. The verified progress is two new inequivalent 36s, an explicit size-37 maximizer of the four-direction relaxation only, the full minimal-trade classification plus impossibility of size-five trades, and the three fixed-profile exclusions. The current attempt begins at 38 cells and asks whether deleting a single shared conflict point can give a true 37. At this checkpoint the best such diagnostic trial is 38 distinct even cells with four forbidden triples (all 8,436 determinants checked independently). Their common intersection is empty, so this diagnostic still yields no 37 by removing one cell. The independent 37 checker is still required for any later output.

The coordinated follow-up is queued in the same one-core lane. It scouts new four-direction profiles, deduplicates all four colour-preserving board isometries, skips the three already closed profiles, prioritizes low-conflict samples, and checks each selected profile with exact native branching and, when possible, independent PB. The user can reproduce the unresolved profiles without rerunning the first-pass local neighborhoods. No remote commit was made by this lane.

### 17:02 UTC · overfull stage complete; unique-profile scout started
The 38-to-37 strategy completed 26,919,936 transitions from the dedicated seed. Its best 38 remained at four forbidden triples without one common point, so deletion of one did not work. The exact repairs made 845 sampled starts, exhausted 807 restricted trees, and met the node cap on 22; the rest failed before a tree. The one 36-point output was equivalent to the first new 36 already checked, not an additional result. The scout started at 17:02:35 UTC in the same slot. See [SCOUT.md](SCOUT.md) for reproduction. Neither the negative heuristic phase nor the compound state cap establishes any global exclusion.


### 17:06 UTC · third distinct 36; sampling now forces genuinely new signatures
A third valid, inequivalent lower-bound example was audited: [third-new-36-witness.txt](third-new-36-witness.txt), with all 7,140 determinants passing. Its maximum overlaps with the four main first-pass controls are 9, 10, 9 and 8. Its maximum overlaps with the two earlier new R02 results are 28 and 7 (so it is not claimed to be far from the first of those). All 252 direct same-colour additions were tested; the best additions still yield two forbidden triples.

The initial unbiased scout's first two clean four-direction profiles were exact symmetry duplicates of the already closed profiles with 8 and 5 bad triples. They will be skipped, not retested or counted as fresh. A follow-on PB sampler is queued in the same slot. It adds explicit no-good constraints to avoid both those profiles and their colour-preserving board images, preserving the original four projection capacities. It saves fresh models before asking a separate checker for native exhaustive or independent PB results. Sampling no-goods are not theorems: withholding a previously sampled profile from resampling is not an exclusion unless the exact check establishes it.

### 17:09 UTC · new profiles, not repeats by symmetry
The completed 390-second scout made 34,529,280 transitions, collecting three candidate profiles. Two were merely colour-preserving board isometries of previously closed profiles and did not enter the exact checker. The third, `progression/scout.pool.3.txt`, is a fourth genuinely distinct complete XYSD exclusion: native EXHAUSTED (292,887 nodes, 189,599 leaves, 0.61 s) and independently formulated PB UNSAT (2 s). The exact input/log hashes and canonical words are in [progression/scout-fibres/ledger.jsonl](progression/scout-fibres/ledger.jsonl); no-corner frame key 583101. This tag has been provided to the sibling team without counting it as a whole diagonal-root exclusion.

The follow-on generator started at 17:09:13 UTC in the same one-core lane. It adds diversity no-goods excluding all symmetries of those four already-seen signatures, then temporarily excludes each additional sample from **sampling** to avoid repeats. Such no-goods alone do not add a single mathematical exclusion. Every new profile sent to the exact checker is tagged independently.


### 17:18 UTC · R02 finished, verified and ready for one commit
**The exact 24 × 24 monochromatic maximum remains 36 or 37.** No all-line 37 was found. R02 ran from about 16:00 to 17:18 UTC with one low-priority native compute lane and no Actions or outside submissions. It produced three checked, pairwise inequivalent 36-point examples (files in this directory), the separate four-direction size-37 sample and its complete list of 24 invalid all-line triples, the exact minimal-trade classification, impossibility of size-five trades, and the exact fixed-profile results.

The completed sampler delivered 15 no-corner, all-two profiles with previously unseen full canonical signatures. Every one was excluded by both the independent integer brancher and the PB formulation, including the final sample and the four verification-only cases. Adding the first three fibres and one scout profile yields **19 distinct full fixed XYSD profiles**, not 19 diagonal roots or boundary frames. The native verification totals 20,043,196 nodes and 12,891,047 failure leaves; entered scope is only these 19 signatures. [VERIFIED-PROFILES.json](VERIFIED-PROFILES.json) binds all point files, canonical words, frame tags and the native/PB logs with their SHA-256 digests. Replay the binding and distinctness check with `python3 -B merge_verified_profiles.py`. The no-corner branch has received the exact tags to avoid double counting.

Experimental outcomes remain below a full construction: best ordinary 37-cell trial two forbidden triples; best four-direction-compatible trial five other-slope conflicts; best overfull 38 trial four forbidden triples without one common cell ([OVERSIZE-AUDIT.json](OVERSIZE-AUDIT.json)). The dense unconditioned PB run expired without result. None of these attempts gives a global proof. All loops specified in this round are finished; this directory has no running processes.

**Continue:** use the wider exact S/D profile exclusions supplied by the sibling upper-bound lanes as conditional constraints in a global 37 search. Keep the 19 settled full signatures out under every even-colour-preserving isometry; do not mistake arbitrary timeout candidates for exclusions. The next lane is separate so this snapshot stays reproducible.
