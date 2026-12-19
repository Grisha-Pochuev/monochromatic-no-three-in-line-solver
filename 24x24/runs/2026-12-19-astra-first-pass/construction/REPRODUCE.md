# Reproduction guide

Run these commands from this directory. The standard-library checker has no network access. No external code or data file is vendored here. Full replays use GNU C++17 and Node.js (plain JavaScript, no packages), and are single-threaded. Exact searches marked completed below are finite; runtime depends on hardware. Commands place generated files in a local `replay/` folder.

## Witnesses and two-source rational certificates

```sh
python3 verify.py
mkdir -p replay
curl -fL 'https://raw.githubusercontent.com/cohenmax95/checkerboard-no-three-in-line-n24/v1.1.0/construction_p0_36.json' -o replay/cohen36.json
python3 verify.py --cohen replay/cohen36.json --replay-dir replay
```

The optional argument first checks the credited original and its overlap with our examples. It then verifies all 36 certificates using only integer arithmetic. The `--replay-dir` option writes ordinary point lists for the commands below, including the two local one-point variations obtained by inserting (0,6) and deleting respectively (15,21) or (16,22). No source file from Cohen is copied into this repository.

For a fixed same-colour union `U`, each certificate has denominator `d` and nonnegative integer line weights `y_L`. Number maximal collinear sets of size at least 3 by lexicographically sorting their index lists, with the point indices themselves ordered lexicographically. Let `a_p = sum(y_L, L contains p)`. Give each cell the additional weight `max(0,d−a_p)`. All cells are covered to weight at least `d`. As every line contains at most two selected cells and each cell can be chosen at most once, the weighted cover bounds the number selected by `(2 sum(y_L) + sum(max(0,d−a_p)))/d`. The checker regenerates all lines independently from input point pairs and asserts the resulting rational bound is strictly less than 37 in every union. The 36-points lower bound for each union is automatic. Identity copies of the same example need no certificate.

An independent exhaustive cross-check for the same unions:
```sh
g++ -O3 -std=c++17 code/mix.cpp -o replay/mix
replay/mix replay/published36.txt replay/flammen36.txt replay/flammen18-36.txt replay/multi-series.36.12.txt
```
The latter has a per-case wall-clock cap. It originally returned `ALL 36/36`; if it says `UNKNOWN` on a slow machine, the Python certificates still replay exactly.

## No nontrivial symmetry, and exact neighbourhoods

```sh
mkdir -p replay
g++ -O3 -std=c++17 code/qfold.cpp -o replay/qfold
replay/qfold code/symmetric.jobs replay/qfold
g++ -O3 -std=c++17 code/reflection.cpp -o replay/reflection
replay/reflection
g++ -O3 -std=c++17 code/local.cpp -o replay/local
replay/local replay/published36.txt 0 11
for f in witnesses/*.txt; do replay/local "$f" 0 10; done
node code/verify_translations.mjs replay
node code/verify_six_ball.mjs replay 5
```

Colours are equivalent. On the even colour the half-turn and the reflection in `x+y=23` have no fixed points. The other symmetries besides transpose either exchange the colours or are the identity. Transpose would require exactly one fixed point `(j,j)` and 18 distinct off-axis pairs, since no diagonal contains three points. Half-turn reduces to `0 ≤ j ≤ 11`. Both C++ scripts exhaust the candidates: the first branches over all transpose orbits, the second checks each fixed point separately with independent collinear blockers. Both use the integer line-cover from [Cohen](https://github.com/cohenmax95/checkerboard-no-three-in-line-n24/blob/v1.1.0/dual_certificates.json), with budget `8046−37·213 = 165`. The second groups the exact deficit in symmetric pairs. The remaining paired budget is `72−a(j)−s(j)`, where `a,s` are the axis and sum-diagonal weights. It is nonnegative only for j=1,2,3,4 (9,24,11,0). The generic search returned `EXHAUSTED`; the specialised search returned no solution in all cases. Raise the harmless wall-clock cap in a copy of `code/symmetric.jobs` if needed.

For a 36-set `C`, any 37-set that deletes exactly `d` of its points retains `36−d` and must add `d+1` from outside `C`. The programs enumerate all deleted subsets in scope, then exhaust all possible additions with integer line tests. Verified absence in these local neighbourhoods is not a proof over all 37-subsets. For the translated copies, the full overlap threshold is 29, and the code enumerates every nonzero integer translation with at least that many in-board points. Common board symmetry normalizes orientation, and a reflection can normalize parity if the translation is odd. The local swaps test starts with Cohen, its two verified neighbouring variants, and the three included examples. It tests all exact d=1..5 replacements, not a sample.

## Affine-census exclusions

```sh
mkdir -p replay/corpus
base='https://wwwhomes.uni-bielefeld.de/achim/no3in/download/solutions_by_symmetry'
for t in iden rot2 dia1 rot4 dia2; do curl -fL "$base/$t/n18_$t" -o "replay/corpus/n18_$t"; done
for t in iden rot2 dia1 rct4; do curl -fL "$base/$t/n19_$t" -o "replay/corpus/n19_$t"; done
node code/verify_frontier32.mjs replay/corpus
node code/verify_windows_independent.mjs replay/corpus
```

The two generator output sets must match exactly. The completion stage in the first script checks each scope by two algorithms. The external files are credited mathematical input data and are not bundled. The prior run checked their counts, validity and pairwise inequivalence. The published census completeness is assumed, not reproved. The staged quick audit does not download the data or restart these searches.
