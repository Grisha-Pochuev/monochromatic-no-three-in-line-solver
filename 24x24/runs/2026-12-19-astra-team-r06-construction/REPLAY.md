# Reproduce R06

Inputs are the three size-36 coordinates published in the R02 construction run. The older source corpus is used only for a deduplication check; no old R01 case is re-searched. Max Cohen's published [36-point example](https://github.com/cohenmax95/checkerboard-no-three-in-line-n24/blob/v1.1.0/construction_p0_36.json) remains linked, not redistributed here. The other three old published input coordinates are in the first-pass construction `witnesses/` directory. Materialize them using R04's `prepare_modular_inputs.py` exactly as described in its REPLAY. Two supplementary R01 controls are reproducible as sorted coordinate sets: in Cohen's original set replace (15,21) with (0,6) for `experiment.36.2.txt` and replace instead (16,22) with (0,6) for `experiment.36.3.txt`. Their exact hashes are in `controls.audit.json`.

```sh
R02=../2026-12-19-astra-team-r02-construction
R01=../2026-12-19-astra-first-pass/construction
python3 -B controls.py --prior old-witnesses
sha256sum "$R01/code/local.cpp" # compare the value in native-code.sha256
g++ -O3 -std=c++17 "$R01/code/local.cpp" -o replay-window
i=0
for f in new-36-witness.txt second-new-36-witness.txt third-new-36-witness.txt; do
 i=$((i+1))
 nice -n 19 timeout -s TERM 110 ./replay-window "$R02/$f" 0 9 > "window-$i-native.log"
 nice -n 19 python3 -B independent_window.py "$R02/$f" "window-$i-native.log" \
   --seconds 40 --random-seed "$((20261350+i))" --out "window-$i-pb" > "window-$i-pb.json"
done
```

A shell at d deletions has `C(36,d)` base-selection cases, and checks d+1 additions from the complement of the original base. The native search considers all three retained/outside collision types and preserves correct counts per shell. Existence of a 37 containing at least 36−d base cells is ruled out by the native method only if every shell 0..d was exhaustively covered. The separate PB uses cardinality 37, overlap at least 36−d, and all 3,519 maximal line constraints with no diagonal, corner or residue assumptions. If it times out, it does not corroborate the complete native window. A conditional result holds around a geometric image of the same baseline by invariance; it is not a global board exclusion.

Only after the exact windows genuinely stop, the separate rank method moves entire occupied rows and columns up to rank permutations inside a parity class. An invariant bipartite graph, with row and column vertices and selected cells as edges, has maximum degree two on either side. Its parity-labelled components are paths, cycles, and unused isolated vertices. The pilot groups equivalent incidence types before varying ranks; this imposes no assumptions on other possible types, and its stochastic stage is not exhaustive.

```sh
g++ -O3 -std=c++17 rank_graph.cpp -o replay-rank
nice -n 19 ./replay-rank rank 20261354 150 "$R02"/{new,second-new,third-new}-36-witness.txt > rank.log
python3 -B verify_windows.py --prior old-witnesses
```

A reported size-37 hit is inspected by the verifier directly, rather than relying on its native score. Additional size-36 output only raises the lower bound if it improves on the already known 36; an inequivalent construction of size 36 does not change the interval.

The complement-first verifier is independent of the actual deletion-mask enumeration. For each desired count of added exterior points (d+1), a point carries all pairs of base points that form triples with it. These pairs are disjoint for that point, since a line contains at most two base points. A set of exterior points requires a vertex cover of the union of their pair edges plus deletion of every base point lying on a line determined by two exterior points. It must also avoid any exterior-only triple. The code branches through exterior sets, and a bounded vertex-cover search prunes choices that cannot be repaired with d base deletions. Unlike the native phase, it never counts (inom{36}{d}) choices of deleted base points. Two independent complete outcomes at the same d may corroborate that shell even when the general all-line PB times out.

```sh
g++ -O3 -std=c++17 reverse_cover.cpp -o replay-reverse
i=0
for f in new-36-witness.txt second-new-36-witness.txt third-new-36-witness.txt; do
 i=$((i+1))
 nice -n 19 timeout -s TERM 38 ./replay-reverse "$R02/$f" 9 35 "window-$i-reverse.37.txt" > "window-$i-reverse.log"
done
python3 -B verify_windows.py --prior old-witnesses
```
Only complete shells with literal EXHAUSTED count. The elapsed limit can differ between machines; neither a cap nor source-code preparation constitutes computed coverage.

The publication package contains no old source coordinates. In a checkout with the published R02 construction tree, `python3 -B verify_windows.py` reproduces the completed-shell, audit, determinant and rank results by recomputing the new seeds' eight-isometry canonical fingerprints against the pinned R01 fingerprints. With the optional original R01 source files present, `--prior old-witnesses` additionally reconstructs the exact numerical overlap table. The packed audit uses only the first mode. To reproduce the new overlap limits (if both exact algorithms completed), use `python3 -B verified_caps.py`.

One portable launcher edit made during the live shell interrupted the original sequence before the third independent PB had emitted a result. The three completed native logs and earlier two PB logs were not repeated or changed. The third independent PB was started from the saved exact third native log with the same parameters; `events.log` records this explicitly. Do not edit a live launcher: materialize the replay files in a separate directory.
