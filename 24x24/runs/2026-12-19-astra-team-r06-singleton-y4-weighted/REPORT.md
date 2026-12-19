# R06: new exact weighted marginal envelopes for narrow residual moment nodes

This is a distinct run. Immutable R03–R05 archives are referenced, not edited. For normalized singleton y=4, S/D profile 187 has 10 of 24 moment nodes already excluded. The 14 remaining exact pairs, the inherited released bytes, and the complete old cover are locked in `SEED-R06.json`.

Recompute an inexpensive tag-wise capacity census of the 14 nodes and pick the two whose widest surviving tag is smallest. Add the exact horizontal and vertical quadratic marginals as weighted rows in a local conditional LP, not merely as SAT selectors. The optimizer only proposes multipliers. Prove any bound or forced cell by exact integer upper-envelope arithmetic using those weighted rows. Unclosed wide tags may instead be partitioned on a small exact physical line; preserve every tagged branch. Never retry an older identical CNF with a larger timeout. The scope remains a subset of one S/D profile, not the entire board.

The immediate predecessor is the released R05 run. The verifier pins exact predecessor file digests, not a mutable branch name. A repository checkout should contain the byte-matching R03, R04, and R05 sibling directories.

The exact ranking compared all 14 nodes, using the widest tag's free-point count as the first criterion, then total free points and tag count. It selected (4,2116) with widest tag 204 (12 tags) and (4,2128) with widest tag 205 (6 tags); the next largest-in-the-worst-tag predictor was at least 213. The rating is an ordering estimate, not a proof status.

For each weight vector, use the upper bound of a quota row if its signed coefficient is positive and the lower bound if it is negative. Subtract the weighted row contributions from a scaled unit objective on every point. Add the residual coefficients of forced points and the positive parts on unforced available points. If that all-integer envelope is below the scaled 37 threshold, the tag is excluded. Both quadratic marginals retain their exact integer right-hand sides. We checked the forcing and envelope rules against exhaustive exact small-family placements (540 signed vectors, 90 impossible marginal instances). Ten actual strict tag witnesses have nonzero multipliers on both quadratic rows.

Final repeated replay: (4,2128) has 4 independently checked weighted-integer cuts and two single-tag DRAT refutations. (4,2116) has 6 independently checked weighted-integer cuts and 6 residual tags excluded in three separate overlap-capped two-tag DRAT proofs. Each original DRAT was accepted by the independent checker and then rechecked after rebuilding the exact canonical DIMACS and unpacking the saved trace. The conditional DIMACS enforces **both** exact weighted quadratic sums outright and retains the explicitly verified strengthened residue boxes. No attempt or timeout was counted as an exclusion. The total for profile 187 is now 12 of 24 moment nodes, with 12 genuinely unexcluded.

The next narrowest still-open candidates in the recorded full ranking are (6,2110) and (6,2134) (widest elementary tag widths 213 and 214). For any later attempt, use only the explicit residual cover and a genuinely new conditional restriction or exact local bound when an old group has already been tried.


## Replayed checkpoint

Completed new moment nodes: **2**, [(4, 2116), (4, 2128)]. Profile 187 has
**12** unexcluded moment nodes, and the 62-profile y=4 frontier and
the whole-board interval 36–37 are unchanged.

| Moment | Exact weighted integer cuts | Independently checked DRAT tags | Unexcluded tags |
| --- | ---: | ---: | ---: |
| (4, 2116) | 6 | 6 | 0 |
| (4, 2128) | 4 | 2 | 0 |

The inherited replay needs the released R03, R04, and R05 as sibling run
directories. Verify from this directory in a checkout with those siblings:

```sh
sha256sum -c SHA256SUMS
python3 -B test_weighted_exact.py
python3 -B weighted_tags.py --verify --rerank
python3 -B weighted_sat.py --verify
```

All verification is through exact arithmetic and independent DRAT replay;
SciPy and Kissat are optional for proposing new certificates, not for
checking the supplied ones. Any time-limited solve is labeled UNKNOWN and
its exact tagged subset is recorded. Do not retry the same CNF with a
larger timeout; refine a genuinely unresolved tag by an exact line split
or a new local exact condition. `FRONTIER.json` is the continuation point.
