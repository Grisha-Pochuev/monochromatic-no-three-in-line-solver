# R23: one-corner, all-two 24×24 reconstruction

This run concerns the even checkerboard colour, exactly one selected
eligible corner (normalized to (0,0)), exactly two points on every edge,
and a 37-point target. All collinear triples, at arbitrary slopes, are
forbidden. S and D are the sum and difference occupancy words, in increasing
line order. An anchor @a requires the second point (a,a) on D=0.

[R22 public baseline](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/9b6f5aa6bcaac41762fc7a01b22711f504072a3d/24x24/runs/2026-12-19-one-corner-r22-repro)
had 29 open profiles and 387 open anchors. This run entered only the
profile `100222222222222222222000 01122222222222222221200` and only its
three remaining anchors @18, @19, and @20. [The exact plan](PROOF-PLAN.jsonl)
identifies each original and new CNF by SHA-256, with 2,634 variables
and 67,482 clauses in each new formula.

The strengthened model charges the least extra diagonal-transport cost
for switching a physical cell. A separate exact integer implementation
confirmed all 732 conditional costs on these three anchor inputs and
2,912 appended binary clauses per anchor; no extra auxiliary variable
or unconditional forced cell was obtained by this relaxation. All 125
earlier DIMACS hashes reconformed. See [derivation](FLOWARC-CHECK.md)
and [verification record](audit-flowarc-actual24.json).

All three new original DRAT traces were independently verified and
passed a second verification from a clean private release. The target
profile is closed. **28 profiles and 384 anchors remain open** in this
subclass, with 128 recorded checked traces overall. See [frontier](FRONTIER.json)
and [the exact next-case list](remaining-384-anchors.keys). This does
not close the whole 24×24 board, whose maximum remains between 36 and 37.

## Verify the inputs and regenerate the three formulas

In a fresh writable copy, use Python 3.11+ with assertions enabled:

    sha256sum -c SHA256SUMS.txt
    python3 -B audit_actual_flowarc24.py
    python3 -B rebuild_r23_cnfs.py --emit-cnf generated

The second command independently recomputes the forced costs, verifies
the three sets of appended clauses and checks all 125 earlier CNF
digests. The last command builds and validates the three new exact
formulas, including a determinant check of all 50,120 forbidden triples.
Reproducing the formula alone is not an UNSAT proof.

## Generate and check new DRAT proofs

This repository folder does **not** contain archived DRAT payloads. The
archived hashes in the plan identify the original verified traces, but
freshly generated traces need not have identical bytes. Trusted
[Kissat 4.0.4 at 8af8e56](https://github.com/arminbiere/kissat/tree/8af8e56f174b778aef3aa45af9f739b2a5f492c2)
and the included MIT verifier can produce and independently verify
new traces against exactly the pinned CNFs:

    cc -O2 drat-trim.c -o drat-trim24
    touch lane.lock
    nice -n 19 python3 -B sat_diag_tail24.py --shared . --solver /path/to/kissat --drat ./drat-trim24 --kissat --binary-output --flowarc --fresh-replay --keys r23-actual-profile.keys --seconds 450 --per-case 95 --verify-seconds 240 --limit 3
    nice -n 19 python3 -B drat_replay24.py --shared . --verifier ./drat-trim24 --audit-formula --seconds 360 --record

Confirm that all three keys are DRAT_VERIFIED and independently replayed.
A timeout or failure to regenerate a proof leaves that case open in
the fresh run; increase the time limit or use an independently verified
copy of the original proof. One variant grouping timed out before this
run; because the new proofs are for different scoped formulas, this is
not a controlled speed comparison.

## Continue from the exact published frontier

The next state is exactly `remaining-384-anchors.keys`. Ensure its
SHA-256 matches `FRONTIER.json`; these are unresolved anchors, not
witnesses. To reconstruct the combined exact cover, use the public R22
kit for its integer certificates and fresh or supplied proofs for the
earlier 125 cases; apply only the three unique independently checked
R23 cases before continuing. This folder contains no original DRAT
payload, no private access links and no assumption based on UNKNOWN.
