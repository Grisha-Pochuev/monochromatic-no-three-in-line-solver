# Independent R09 no-corner exclusion

**Verified:** the single complete canonical pair

    002122222222222222220200 01202222222222222222200

cannot be realized by 37 even-colour cells with exactly two on each edge,
both eligible corners absent, and no three collinear. Here the indices of
the two words are x+y=0,2,...,46 and x−y=−22,−20,...,22, respectively. Neither
a 37-point witness nor an upper bound of 36 for the full board was found.
It is unknown whether the same pair was among any of the later lost tests.
The remaining recoverable-start list data are not an exclusion certificate.

The published R05 1,357-word list supplied candidates **only**. It is not
read at replay time. No clause from an auxiliary blacklist, previous
numerical dual, or lost artifact is assumed. The proof uses all physical
line inequalities reconstructed from primitive directions. For any finite
37-point realization in a conditioned mask let A_i, B_j, S_k, D_l be the
numbers in the four corresponding mod-3 classes. In F3² each cell outside
the target block lies in exactly one of its four through-lines, and cells
inside lie in all four. Thus the count in block (i,j) is exactly
(A_i+B_j+S_(i+j)+D_(i−j)−37)/3. Its numerator must be divisible by 3. The
three values of A_0 mod 3 are exhaustive; each forces all A_i and B_j
residues. For each value, enumerate every integer tuple of three A_i and
three B_j within per-mask bounds and with the required total. Bound the
nine block counts by applying each fixed S/D family separately to the
inside/outside cells of every exact line. The intersection of all bounds
and eligible tuples gives rigorous lower and upper capacities.

Three tagged subtrees then enumerate every placement in selected short
physical diagonal lines. Each split uses exact occupancy, not a heuristic
cell omission. There are six internal splits and 30 strict dual leaves
in the checked ledger. For each leaf all inequalities are ordinary integer
a_j·x ≤ b_j on the still-optional cell variables and λ_j are nonnegative
integers. The checker recomputes sum_i min(0,Σ_j λ_j a_ji) − Σ_j λ_j b_j,
checks equality with the recorded positive integer, and thereby rejects
any Boolean realization. SciPy/HiGHS supplied candidate multipliers only;
neither SciPy nor a SAT solver is required to verify. No timed-out root
and no partial tag counts as an exclusion.

## Replay

From this directory, without Python optimization:

    sha256sum --quiet -c SHA256SUMS
    python3 -B check_controls.py
    python3 -B root_proof.py verify independent-ledger.json

The first Python command uses three independently validated positive controls
from [published R02 construction](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/cf5d9c1b001927baf6c1ceb0ad5c68b0f565e95a/24x24/runs/2026-12-19-astra-team-r02-construction).
It verifies all 7,140 exact determinants of each and checks 288 conditioned
masks, including 186 literal branch-cover controls. The second command
must emit INDEPENDENT GEOMETRIC REPLAY 1 with ledger SHA-256
63e2f832fdbfd3eb037be3a4ec22bb7cd3964813b7378587970c1b4e5e724e45.
Replay is independent of historical proof archives. Conditional discovery
results on other roots remain open. Project files use the repository MIT
licence. This package contains only the finite geometry, the single proof,
the public controls, and the independent checker.
