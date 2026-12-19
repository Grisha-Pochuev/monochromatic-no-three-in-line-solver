# R03 reproducibility and guard audit

The inputs are adjacent R02 reports / confirmed leaf or diagonal ledgers, not fresh or re-run proofs. The R02 construction snapshot is published at commit `52f4e739b2bced68bd5b863c898111e3780c45e7`; `VERIFIED-PROFILES.json` is pinned by content SHA in this run. `pin_inputs.py` reproduces the four literal table files and checks every SHA, length, occupancy digit and cardinality. The no-corner table subtracts exactly four separately replayed proofs from the 1,378-page snapshot. The one-corner table comes from the independently cold-checked 66-row block. The eight y=20 rows are a literal subset of the 204-row replayed table; only the eight final verified survivors are retained. The complete input sources and hashes are preserved in [inputs/manifest.json](inputs/manifest.json). Report any mismatched hash as a data blocker, not as evidence of extra exclusions.

Run from this directory, keeping the published R02 construction scripts alongside it. The literal files in this round are already pinned and sufficient to run the searches. Optional reconstruction from the sibling proof artifacts is `python3 -B pin_inputs.py`; that reconstruction requires all three sibling reports and input logs at the named sibling paths.
```sh
python3 -B verify_snapshot.py
python3 -B broad_pb.py --seed 20261337 --run audit --audit-only
nice -n 19 python3 -B broad_pb.py --seed 20261337 --phase exact --focus global \
  --seconds 540 --chunk 135 --run global \
  --hint ../2026-12-19-astra-team-r02-construction/progression/proj.near.txt > global.log
```
Only after the global process stops, a constructive lazy method can prioritize the no-corner branch:
```sh
nice -n 19 python3 -B broad_pb.py --seed 20261338 --phase lazy --focus no-corner \
  --seconds 480 --chunk 133 --run restricted-lazy \
  --hint ../2026-12-19-astra-team-r02-construction/relaxation37-four-directions.txt > restricted-lazy.log
```
The latter's SAT models are provisional until checked against **all** slopes; the full violated maximal lines then become new constraints. An exact native candidate is checked by standard-library Python, independent of the solver:
```sh
python3 -B ../2026-12-19-astra-team-r02-construction/verify_candidate.py global/solution37.txt
```

For a pair of line-count words `(S,D)`, transpose reverses D, the half-turn reverses both, and transpose plus half-turn reverses only S. These transformations and all four mappings of the singleton edge are independently checked on 68 boards. The no-corner canonicalization therefore expands each allowed pair in both directions. The one-corner list only expands the normalized corner's transpose, and a half-turn supplies the opposite selected corner. The singleton list is literal; its transformed words are attached only to the correspondingly transformed sole selected cell and edge. The no-corner, either one-corner, and four singleton predicates are disjoint. A different singleton edge position does not inherit the y=20 whitelist.

In the Boolean solver, a table is an OR over allowed exact occupancy words, represented as a shared decision trie. Each trie edge asserts **equality** to one occupancy digit, so accepting any trie path is equivalent to belonging to the literal expanded table. The constraint is `not class_guard OR allowed_table`: a false guard never restricts S/D. Unconditional earlier exclusions are the 19 separately verified whole XYSD fibres, both corners, and a sole boundary point of normalized coordinate 2. A solver UNSAT without independent proof is not a new global referee-level exclusion.


## Follow-on constructive rectangle walk

For a fixed pair of coordinate observables, swapping second coordinates of the two opposite cells in a rectangle preserves both occupancies; a three-cell cycle does the same. In the ordinary coordinates this preserves X,Y and may change to another allowed S,D pair. In the rotated coordinates `u=(x+y)/2`, `v=(x-y)/2` it preserves S,D and may change X,Y. Two rectangles can also be swapped in one step. The search keeps every trial in the even-colour all-two/no-corner class, checks capacity two in the four projection families, and checks the current necessary S,D pair against the immutable 1,374-row table. Unlike the R02 square swaps, these steps can change the full XYSD signature. Arbitrary-slope violations are scored by exact maximal-line occupancies; they are never allowed in a reported witness. This move graph is not claimed to be connected or exhaustive.

After both PB stages end without a valid witness or an UNSAT result awaiting audit, use the existing 18 admitted R02 seed positions and optionally the best admissible lazy trial:

```sh
g++ -O3 -std=c++17 rectwalk.cpp -o replay-rectwalk
R=../2026-12-19-astra-team-r02-construction
nice -n 19 ./replay-rectwalk inputs/no-corner-1374.keys rectwalk 20261339 300 \
 "$R/relaxation37-four-directions.txt" "$R/progression/proj.profile.txt" \
 "$R/progression/proj2.profile.txt" "$R"/progression/sampler.pool.*.txt
```

The optional additional seed is `restricted-lazy/best-trial.txt`. A seed rejected by the board, class or table check does not enter the walk. The 18 prior seed *words* are in the necessary S,D table. Their use as controls does not re-open the provably impossible complete XYSD tuples that served as starting states; transitions may leave those complete tuples. No conditional UNSAT test on a published exact R02 signature is repeated.

## Min-cost flow and independent fixed-fibre controls

The flow scout gives each S line its exact supply and each D line its exact demand. One capacity-one edge per physical cell links its two diagonals, so saturation of a flow of 37 realizes the two full tally words exactly. Feedback penalizes overfull short and long lines and incentivizes an exactly two-point count on the four boundaries. Only candidates in the all-two/no-corner scope with no X/Y count over two enter the recorded search. The flow step is an approximate constructive method, not an exclusion of any root. Iterations for a root vary by deterministic pseudorandom order and elapsed time. The 1,365-root static input is newer than the running model's 1,374 and was never retroactively applied to either earlier search.

Keep stages serialized. After the rectangle walk really exits without producing a valid 37, use:
```sh
g++ -O3 -std=c++17 flow_scout.cpp -o replay-flow
nice -n 19 ./replay-flow inputs/no-corner-1365-next.keys flow37 20261340 300 \
  inputs/verified-xysd-19.keys > flow.log
```

The optional follow-on verifies only a **fully fixed X,Y,S,D** tuple per distinct candidate, deduplicated against all 19 previous exact signatures. Run in a new copy of this round's folder if preserving the supplied logs:
```sh
R=../2026-12-19-astra-team-r02-construction
g++ -O3 -std=c++17 "$R/fibre.cpp" -o .r03-fibre
nice -n 19 python3 -B end_probe.py > end-probe.log
python3 -B verify_snapshot.py
```

The independent fixed-fibre integer brancher has a 20-second limit per candidate; when it exhausts, a separate full-geometry PB model gets up to 52 seconds. Only concurrence of both is counted as a verification in this restricted scope. A cap, an unmatched solver result, or a failed constructive search does not shrink the 36–37 interval.

For continuation rather than restarting the stopped constructive lazy run, copy its data first and reuse checked true line IDs:
```sh
cp -r restricted-lazy resumed-lazy
nice -n 19 python3 -B broad_pb.py --seed 20261342 --focus no-corner --phase lazy \
  --run resumed-lazy --resume --seconds 480 --chunk 133
```
This restores the active-line set and historical best record, **not** Z3's in-memory learned clauses. The restored best gets an independent exact count before solving. Newer peer tables should be imported into a separate round, preserving this round's checksums and evidence.
