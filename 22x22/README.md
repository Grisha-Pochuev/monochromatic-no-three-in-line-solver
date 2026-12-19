# 22x22 checkerboard no-three-in-line

## Final status (2026-12-19)

**Closed by exhaustive computation: `D_mono(22) = 33`.**

- **Lower bound:** [`config_33.json`](config_33.json) is a valid 33-point configuration. Recheck it with `python 22x22/verify_22x22.py` from the repository root.
- **Upper bound:** The December audit rules out 34 points under the all-lines constraints. The 121 canonical forced-diagonal cases consist of 33 directly excluded cases and 88 split into 2,640 profile cases. The final audit independently checked all 127 jobs then outstanding in the corrected partition, including the remaining subcases of profile 652. They all closed without a 34-point witness. The two checkerboard colours are equivalent by reflection on this even-sized board.
- **Evidence scope:** This is a computational result. For 1,423 earlier exclusions the audit relies on recorded CP-SAT infeasibility outcomes rather than a standalone formal proof trace per case. The final audit archive is separate; the historical run records below do not, on their own, establish closure.

The bounds and open cases quoted below describe their respective historical checkpoints, not the current status.

## Exact upper-bound models

- `prove_upper_22x22_partition.py` — original point model with all maximal grid-line constraints;
- `prove_upper_22x22_pattern_model.py` — exact four-direction patterns plus all remaining lines;
- `upper_certificate_34_four_direction.json` — rational certificate with objective `6470/187`;
- `prove_upper_22x22_main_diagonal_pair.py` — all-line model split by the forced pair on `x=y`;
- `prove_upper_22x22_profile_child.py` — pair-conditional model split by both diagonal saturation counts;
- `run_n22_profile_smoke_shard.py` and `collect_n22_profile_smoke.py` — complete profile smoke infrastructure;
- `run_n22_profile_long_shard.py` and `collect_n22_profile_long.py` — memory-safe long-run infrastructure.

## Saved runs

### Run 29534667942

Archive: `22x22/runs/2026-07-17-run-29534667942/`

The long coarse-model run saved 20 of 21 partitions. Every saved partition was `UNKNOWN`; no 34-point configuration was found and no partition was proved impossible.

### Run 29561750178

Archive: `22x22/runs/2026-07-17-run-29561750178/`

The stronger exact-pattern workflow collected all 21 large partitions:

- `INFEASIBLE`: 0;
- `UNKNOWN`: 21;
- total solver work: 19.45 job-hours.

### Run 29575490884

Archive: `22x22/runs/2026-07-17-run-29575490884/`

The five-hour main-diagonal-pair run recovered all 121 canonical pair cases:

- `INFEASIBLE`: 33;
- `UNKNOWN`: 88;
- `FEASIBLE`/`OPTIMAL`: 0;
- total solver work: 86.31 job-hours;
- total branches: 4,196,533,425;
- total conflicts: 1,185,395,482.

No 34-point configuration was found, but the 88 `UNKNOWN` pairs mean the board is not closed. The 33 exact exclusions must not be recomputed.

### Run 29766054707

Archive: `22x22/runs/2026-07-20-run-29766054707/`

The complete pair/profile smoke finished successfully and collected all 2640 children:

- `INFEASIBLE`: 1864;
- `UNKNOWN`: 776;
- `FEASIBLE`/`OPTIMAL`: 0;
- missing/duplicate/model-invalid: 0;
- newly closed parent pairs: 0;
- solver work: 4.77 job-hours;
- total branches: 368,668,487;
- total conflicts: 97,545,592.

The 1864 exact exclusions are final and must not be recomputed. The remaining 776 children are listed in the balanced long schedule stored with this run.

### Run 29770927206

Archive: `22x22/runs/2026-07-21-run-29770927206/`

The memory-safe 5h50 rerun processed all 776 survivors from run `29766054707`:

- `INFEASIBLE`: 606;
- `UNKNOWN`: 170;
- `FEASIBLE`/`OPTIMAL`: 0;
- missing/duplicate/model-invalid: 0;
- newly closed main-diagonal pairs: 35;
- remaining main-diagonal pairs: 53;
- memory-guard records: 0.

Together with the 1864 children closed by run `29766054707`, exactly 2470 of the 2640 profile children are now proved impossible. The remaining 170 children are the only exact frontier for a 34-point configuration. Source run: https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/actions/runs/29770927206

### Run 29795643015

Archive: `22x22/runs/2026-07-21-run-29795643015/`

The exact follow-up processed all 170 survivors from run `29770927206`:

- `INFEASIBLE`: 114;
- `UNKNOWN`: 56;
- `FEASIBLE`/`OPTIMAL`: 0;
- missing/duplicate/unexpected/model-invalid/technical: 0;
- newly closed main-diagonal pairs: 23;
- remaining main-diagonal pairs: 30;
- cumulative exact exclusions: 2584 / 2640.

Source run: https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/actions/runs/29795643015

### Run 29815441947

Archive: `22x22/runs/2026-07-21-run-29815441947/`

The exact follow-up processed all 56 survivors from run `29795643015`:

- `INFEASIBLE`: 46;
- `UNKNOWN`: 10;
- `FEASIBLE`/`OPTIMAL`: 0;
- missing/duplicate/unexpected/model-invalid/technical: 0;
- newly closed main-diagonal pairs: 20;
- remaining main-diagonal pairs: 10;
- cumulative exact exclusions: 2630 / 2640.

Source run: https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/actions/runs/29815441947

### Run 29842033980

Archive: `22x22/runs/2026-07-21-run-29842033980/`

The exact follow-up processed all 10 survivors from run `29815441947`:

- `INFEASIBLE`: 8;
- `UNKNOWN`: 2;
- `FEASIBLE`/`OPTIMAL`: 0;
- missing/duplicate/unexpected/model-invalid/technical: 0;
- newly closed main-diagonal pairs: 8;
- remaining main-diagonal pairs: 2;
- cumulative exact exclusions: 2638 / 2640;
- solver work: 43.02 job-hours.

Source run: https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/actions/runs/29842033980

### Run 29868888706

Archive: `22x22/runs/2026-07-22-run-29868888706/`

Twenty independent full-budget attempts processed the final two exact children:

- child `652`: 10 × `UNKNOWN`;
- child `1132`: 5 × `INFEASIBLE`, 5 × `UNKNOWN`;
- selected exact status of child `1132`: `INFEASIBLE`;
- selected exact status of child `652`: `UNKNOWN`;
- complete replica records: 20 / 20;
- missing/duplicate/unexpected/contradictory/model-invalid/technical: 0;
- cumulative exact exclusions: 2639 / 2640;
- solver work: 104.30 job-hours.

Source run: https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/actions/runs/29868888706

## Historical status (2026-10-10)

Symmetry audit (`SYMMETRY_AUDIT_2026-07-22.md`): only the 1510 analytic exclusions survive from the
historical partition; 1130 children were reopened.

Strict exclusions in the 2640-child partition:

- 1510 analytic (certificate-defect bound);
- 402 exact Farkas certificates (`webchat/2026-10-10-farkas-gap/`);
- 502 INFEASIBLE in gap run 38029269220 (`runs/2026-10-10-run-38029269220/`), valid via the
  complementary-orientation lemma;

total **2414 / 2640**. Open: 225 gap children (`runs/2026-10-10-run-38029269220/remaining_children.txt`)
and child 652 (63 subcases r,c,A; `webchat/2026-10-10-round2/`).

Next run: round 2 (`webchat/2026-10-10-round2/README.md`), 288 items, 20 shards × 5h40.

Certified status: `33 <= D_mono(22) <= 34`. UNKNOWN is not a proof.
