# R08: exact axis occupancy for singleton y=4, profile 187

This is the even-parity normalisation with x=0 containing exactly (0,4)
and each other boundary containing exactly two points. The pinned R07
checkpoint was 56d322055229f00875b1f857f878822db64001aa, 19 of 24 moments of one S/D profile
excluded; R08 examines only (6,2138). It does not cover the other open
profiles, singleton positions, or the all-two case.

The residue-tag cover was reconstructed from the geometry and verified
integer quantities, not inferred from previous timeouts: three exact
tags, 1 cut by exact integer bounds before
SAT. This checkpoint contains 2 actual verified DRAT trace(s).
All tags are closed; this exact moment is excluded. The verified total is **20/24** in profile
187; the y=4 frontier of 62 profiles and whole-board bound 36–37 are unchanged.

| Tag | Broad exact result | Line index if split | Terminal states |
| --- | --- | ---: | --- |
| (3, 4, 3, 5, 5, 5, 4, 4, 4, 10, 15, 12, 12, 13, 12) | DRAT | None |  |
| (4, 5, 4, 4, 4, 4, 4, 4, 4, 13, 12, 12, 12, 13, 12) | DRAT | None |  |

## Encoding

On an axis line at most two points can be selected. For its optional
Boolean placements, advancing by x replaces the indicators a,b
(at least one, at least two) by a OR x and b OR (a AND x).
These are equivalences in the formula. Thus that optional count is
a+b, not just an upper bound. Add the previously fixed occupancies as
constants. Square and first moments, the count at odd coordinate and
the three axis residue counts can share these short exact counters.
For the nine mod-3 tiles we bind their separate exact counts. The
first moments come directly from the exact s=x+y and d=x-y marginal
words. For equal x,y parity r, set U is the number of odd (x+y)//2 values,
and V is the number of odd (x-y)//2 values. If m is the odd-point count, there must be exactly
(U+V-m)/2 even-parity points and V-(U+V-m)/2 odd-parity points with
unequal upper bits of x,y modulo four. This is a linear identity per
point; the replayer has an exhaustive test on all 288 locations.

The proof formulation is distinct from the original pointwise weighted
adding circuit of R07. A facet using a fixed-count physical line, when
needed, is carefully split into every subset of its admissible optional
points of the allowed size. The checker recomputes these subsets and
conditions the geometry and quadratic marginals. A broad timeout
does not exclude any branch. The two sides of the actual solver output
and independently rebuilt proof input were checked by drat-trim;
verify the canonical file and complete raw trace hashes separately.

## Check and continue

Extract the byte-matching R03–R07 archives in one checkout, then this
archive alongside their run directories, keeping its 24x24/runs prefix.
Verify here (Python 3.10+ and a C compiler, no SAT solver needed):

    sha256sum -c SHA256SUMS
    python3 -B axis_r08.py --test
    OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 nice -n 19 python3 -B axis_r08.py --verify

The tests use 255 underlying Boolean assignments for the threshold
gates and all 288 checkerboard cells for the parity identity. For
generation, use the preexisting pinned Kissat 4.0.4 solver from R07,
this script's --solver argument and a 45-second per-formula cap.
SciPy proposes numeric dual weights; neither library is used during
the mathematical verification of the preserved proofs.

The continuation is FRONTIER.json, including every still-open moment
and exactly what remains in the reviewed tag cover. Run checkpoint:
complete prescribed R08 target sweep. No conclusion about a different S/D profile follows.
