# R11: conditional convex hull on the 24×24 no-corner branch

This run tested **72 previously untested** canonical S/D pairs from the
public R05 priority list. Complete independent exclusions: **0**.
No tested pair is eliminated by this run.
The problem concerned exactly 37 even-colour cells, two on each edge,
without (0,0) or (23,23), and with no collinear triple of any slope.
The whole-board result remains **36 or 37**. The R05 list supplies input
order only: its historical pruning and the lost 1,284-root archive are
not used by a single proof leaf. R09 and R10 were not repeated.

## Exact conditions

Write A_i and B_j for the three modulo-3 axial counts. Counts S_k and D_l
are already determined by the two exact words in each root; their indices
are x+y=0,2,…,46 and x−y=−22,−20,…,22. In the 3×3 residue grid the four
directions through a residue cell account for every other cell once and
the residue cell itself four times. Its count is therefore
(A_i+B_j+S_(i+j)+D_(i−j)−37)/3. A_0 mod 3 gives three exhaustive cases.
Each case forces every other A/B residue and allows explicit enumeration
of all six A/B integers that lie within its per-mask X/Y/S/D line bounds.
Require each of the nine implied counts to be integral and within its own
per-mask line bounds. Enforce all 15 counts jointly. A table of possible
integer tuples is a finite list, not an independence approximation.

For each exact tuple, propagate physical quotas and all maximal lattice
lines. Eliminate a tuple only by local monotone contradiction. Each
surviving tuple has a nonnegative selector λ; their sum is one. An actual
arrangement extends to this relaxation by setting just its own selector
to one. The 15 count equalities use the same selectors. A point required
by some tuple selectors has x_p ≥ their sum; a point unavailable under
a set of selectors has x_p + their sum ≤ 1. This is stronger than using
the marginal minimum and maximum of each of the 15 counts in isolation.

A remaining subproblem is split by every possible placement on a short
exact diagonal. Every terminal contradiction is either finite arithmetic/
propagation or a positive integer dual gap: add the chosen valid rows with
nonnegative integer multipliers and minimize the left side over the unit
box. The minimum must strictly exceed the summed right side. The verifier
uses Python integers throughout. Numerical HiGHS merely suggests vectors;
a timeout, fractional solution, or unverified dual never settles a case.

## Result and continuation

- Scope: 72 literal canonical diagonal pairs; no duplicates in the
  325 previous attempted pairs retained in prior-attempted.keys.
- Proof trees: 0 complete internal splits,
  0 exact integer dual leaves,
  0 arithmetic/propagation leaves.
- Discovery generated 11896 raw arithmetic vectors and 11896 surviving
  local vectors across all attempted nodes; largest single counts were
  100 and 100, respectively. These are arithmetic counts, not boards.
- Retain the OPEN cases as open. For a different method or new inputs,
  continue with R05 priority minus the prior and R11 attempted lists.
  Do not repeat this bounded run on its timed-out subcases.
- Whole-root count is not completeness of the historical R05 frontier.

## Reproduce

    sha256sum --quiet -c SHA256SUMS
    python3 -B oracle11.py
    python3 -B hull11.py verify proof-r11.json
    python3 -B hull11.py inspect proof-r11.json

Do not use Python -O. The replay needs only Python 3.10+ and the local
certificate; run with one core. The first command is content integrity.
The geometric test checks three public valid 36-point controls, each
with 7,140 exact determinants; it also checks positive selections in
both strengthened and unstrengthened count models. The exact proof
replay emits count 0 and ledger SHA-256 ca3d163bab055381827226140568f3bef7eaac187cebd76878e0b63e9e442356.
Discovery can be repeated on the same recorded finite input with SciPy
and NumPy, e.g.:

    python3 -B cohort11.py > /tmp/eligible.keys
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 nice -n 19 \
      python3 -B -W ignore hull11.py solve /tmp/new-ledger.json /tmp/eligible.keys 1 72 0.9 180 2

Use a fresh output ledger. Timeouts depend on the machine. Only exact
replay of the included ledger is a claim for reproducibility.

The pinned input bytes are from
[public R05](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/blob/cf5d9c1b001927baf6c1ceb0ad5c68b0f565e95a/24x24/runs/2026-12-19-astra-team-r05-construction/inputs/no-corner-1357.keys).
The three valid 36s are from the same commit's R02 construction.
Project sources and this finite data are MIT. This packet carries neither
local binaries, closed research, nor external board proof archives.
