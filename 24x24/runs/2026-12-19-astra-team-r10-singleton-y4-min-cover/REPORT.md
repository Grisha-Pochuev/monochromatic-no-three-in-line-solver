# R10: selecting and checking one y=4 singleton profile

This is the even-parity normalisation with x=0 containing only (0,4)
and each other boundary containing exactly two points. The pinned
predecessor is R09, commit fc3f069c1d463d3c3fd73ce4fdc28a1904b10443, with 61 listed open
diagonal profiles. This run does **not** enter the already closed #187.

Out of exactly 61 profiles, the ranking chooses **#274**. The first
criterion is the total number of admissible (vacancy moment, exact mod-3
residue tag) branches in the score-budget relaxation; this is a forecast
of exact proof workload, not a feasibility claim. Ties are resolved by
the number of moments, the free-cell count in the previous exact box,
and the profile index. The minimum score is [50, 16, 255, 274].
RANKING.json lists the complete deterministic census and input hashes.

## Verified result

The initial exact vacancy moment cover has 16 nodes;
7 were removed by independently checked
integer root bounds in this run. Total verified excluded moments at this
checkpoint: **16/16**.
The profile is **fully excluded**.
There are **60** other or still-open profiles in
the exact y=4 continuation ledger. The whole-board maximum is unchanged,
**36–37**. Stage: complete R10 selected-profile sweep.

| Moment | Full tag count | Exact integer tag cuts | Additional complete tag excludes | Validated DRATs | Status |
| --- | ---: | ---: | ---: | ---: | --- |
| (4, 2164) | 4 | 4 | 0 | 0 | closed |
| (4, 2176) | 4 | 4 | 0 | 0 | closed |
| (4, 2180) | 2 | 1 | 1 | 1 | closed |
| (6, 2166) | 6 | 6 | 0 | 0 | closed |
| (6, 2170) | 3 | 2 | 1 | 1 | closed |
| (6, 2174) | 3 | 3 | 0 | 0 | closed |
| (6, 2178) | 6 | 6 | 0 | 0 | closed |
| (6, 2186) | 3 | 3 | 0 | 0 | closed |
| (6, 2190) | 3 | 3 | 0 | 0 | closed |

The detailed stage records show 32 strict integer tag cuts,
2 further complete tag exclusions, and 2 retained DRAT
traces. For a wide tag, the solver may use disjoint exhaustive choices of
a physical line whose occupancy is exactly fixed. Every leaf retains its
own replayable geometry and formula. A timeout alone is not an exclusion,
nor is a partial set of leaf refutations a whole-tag exclusion. The run
does not repeat a timed-out identical DIMACS.

## Verify and continue

Assemble the byte-matching R03–R09 predecessor archives and this archive
in a single checkout, preserving the 24x24/runs prefix. In this directory:

    sha256sum -c SHA256SUMS
    python3 -B solve_r10.py --test
    OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 nice -n 19 python3 -B solve_r10.py --verify

The independent checker recompiles DRAT-trim using a C compiler and
reconstructs the exact compressed occupancy DIMACS before proof replay.
Python normal assertions must be enabled. SciPy only proposes weights
during optional generation and Kissat only emits proofs; neither is
required for the verification. To separately recheck the complete
61-profile forecasting census, run python3 -B rank_r10.py --verify.
These are different checks: the forecasting order is not a premise that
turns any unresolved formula into a proof.

Continuation: FRONTIER.json records exactly the remaining y=4 profiles and
every still-open moment in the chosen profile. The proof files and interim
tags record what remains inside each examined moment. Keep the prior
records immutable and avoid retrying identical timed-out instances.
