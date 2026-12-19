# Independently checked no-corner roots: R10

This stage verifies 5 additional full S/D pairs, all different from the
previously published R09 pair. It does not repair the missing proof of
completeness for the recovered 1,357-list. The result is not a new global
bound and makes no subtraction from an unverified historical frontier.
The board remains between 36 and 37 points. The report concerns only
even-colour 37 configurations, without either eligible corner, and with
exactly two points on every edge.

For the proof rules of the ordinary verifier and the mod-3 counting identity,
see the methodology below. The axis variant adds X- and Y-family caps to
these tagged region capacities, using disjoint physical lines. For a region
U, a line h with interval [l,r] and current mandatory/possible cells F,P
contributes a lower max(|F∩h∩U|, l−|P∩h∩not U|) and upper
min(|P∩h∩U|, r−|F∩h∩not U|). Sum these separately over each of X and Y, and
intersect the resulting ranges with the previously proved S/D bounds.
Here l=2 on required edges and 0 elsewhere, and r=2 everywhere. This is
a mathematically necessary restriction for any realization, not a way of
assuming exact X/Y words. Cold replay restores the same integer constraints
from geometry, then checks each leaf and every exact split.

Each dual has only nonnegative integer multipliers of reconstructed inequalities;
the replay checks that the minimum of the combined left-hand side over the
coordinate box strictly exceeds the combined right-hand side. Floating-point discovery is not part
of replay. Any timed-out case, solver resource error or fractional solution
was left open. The 1,357 file was used solely for selecting cases.

    sha256sum --quiet -c SHA256SUMS
    python3 -B check_controls.py
    python3 -B quota-controls.py
    python3 -B root_proof.py verify proof-base.json
    python3 -B root_quota_plus.py verify proof-axis.json

The two exact replay counts are 4 and 1. In each mode the 288
positive controls use the same three valid public 36-point boards, separately
checking every original triple and every tested literal split. Controls are
not additional no-37 cases. Licensing follows the public project MIT licence.

## Exact modulo-3 split rule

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

