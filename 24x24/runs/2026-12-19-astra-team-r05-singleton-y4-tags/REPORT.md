# R05: separate exact residue-tag refinement of two singleton y=4 moment nodes

R03 and R04 final releases are read-only inputs. This run covers only (6,2106) and (6,2142) inside profile 187, a particular S/D projection for a 37-point even-colour singleton (0,4). The prior R04 frontier has 16 unexcluded moment nodes after two integer cuts and six DRAT-checked exclusions. The whole-board maximum remains 36–37.

Do not repeat the combined version-3 four-node formula or assign it a longer timeout. For each of these two moment nodes, first split exhaustively by exact modular tags. Each tag fixes nine mod-3 cell counts and six axis margins, and exact support enumerates its own row/column intervals instead of using their union over the moment node. Reprice the inherited crop duals on each conditioned box and check every LP-derived claim with integer arithmetic. Only if gates remain, generate a materially tightened conditionally-gated CNF and check an original DRAT before counting any further exclusion. Use one low-priority CPU and preserve all UNKNOWN cases.

The released predecessors are [R03 H2 at 8fdb8ba](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/8fdb8ba92b5aa4eebd4f7322c856746580c8d296/24x24/runs/2026-12-19-astra-team-r03-singleton-y4) and [R04 at 7c69409](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/7c69409ad3babf6750a698faf2c4f8fa5ecad172/24x24/runs/2026-12-19-astra-team-r04-singleton-y4-moments). The verifier only reuses byte-matching predecessor inputs and does not change those runs.

Final independent checks: (6,2106) has four feasible formal residue tags in its exact cover; one was refuted by exact integer bounds and the other three by a single independently checked DRAT that was replayed after rebuilding its exact DIMACS. For (6,2142), two of its three formal tags were excluded by integer cuts and the remaining tag by a separate independently checked and replayed DRAT. All four members of the earlier timed-out version-3 batch have now been certified separately between R04 and R05. No timeout was promoted to evidence; these two tests used the same 45-second per-solver cap with different formulas.

The natural next two still unexcluded nodes in this S/D profile are (6,2110) and (4,2132), continuing the exact per-tag intervals and local proof checks from this run. They are not represented as checked by this archive.


## Replayed outcome

New complete moment-node exclusions: **2**. Their exact indices are [[6, 2106], [6, 2142]]. Profile 187 still has **14** unexcluded moment nodes. This is not a full profile exclusion and does not change the 62-profile y=4 frontier or the whole-board 36–37 interval. The originally attempted 75-second version-3 four-node batch remains UNKNOWN; this distinct split uses fixed residue tags and newly checked LP boxes.

The immutable sibling runs are R03 `2026-12-19-astra-team-r03-singleton-y4` and R04 `2026-12-19-astra-team-r04-singleton-y4-moments`. Use a checkout containing those released files. From this directory:

```sh
sha256sum -c SHA256SUMS
python3 -B tag_proof.py --verify
```

This rederives the exact accepted tag partitions and the matching LP bounds, checks regenerated DIMACS and hashes, and independently checks the original compressed DRATs when present. It needs Python 3.10+ without optimization and GCC for the previous DRAT-trim C source; it does not depend on SciPy for acceptance. For continued work use only `unexcluded_moment_nodes`; do not rerun timed-out groups unchanged. A future cut may condition on an individual unresolved tag or continue the next unexcluded moment node from the same inherited profile.
