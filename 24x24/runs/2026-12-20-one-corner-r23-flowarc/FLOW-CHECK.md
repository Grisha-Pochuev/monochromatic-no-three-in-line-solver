# Exact residual transport hints (private continuation)

Only normalized 24×24 one-colour boards with exactly one eligible corner and
two selected points on each edge are considered. No whole-board conclusion
follows from this conditional stage.

Given an admissible pair of exact diagonal words and the signed pins of one
case, delete every pinned variable from the transport relaxation, reducing the
two quotas where the variable is pinned true. For a group case, the chosen
origin and exact occupancy 2 on the main diagonal imply exactly one additional
main-diagonal point in the specified group; other main-diagonal candidates
may be omitted from this transport relaxation. Quotas of zero also forbid
their corresponding cells. Each remaining physical cell is a unit-capacity
edge from its sum diagonal to its difference diagonal, of nonnegative point
excess cost c.

The integer transport solver finds a feasible reference flow x0 of cost m.
Feasibility is checked directly by both sets of integer quotas. On every
residual arc from u to v (forward at cost c for a reference-absent cell,
backward at cost -c for a reference-selected cell), verify that the integer
reduced cost c_arc + pi[u] - pi[v] is nonnegative. For any feasible x, changes
from x0 form a circulation in those arcs; the potential contributions telescope
to zero. Hence the selected point excess of x is exactly m plus the sum of
these nonnegative prices for all flipped cells. This argument proves both
optimality of the reference transport and the reduced cost identity. The
implementation adds *no* assertion if a transport flow could not be obtained.

The original fixed-size weight identity is
`2*sum(line_weights) - 213*37 = 8046 - 7881 = 165`.
Subtract the diagonal deficits and fixed-selected point excess. The resulting
budget r is exactly the sum of all free point excess and the two axial vacancy
contributions. Replace free point excess by m plus the residual flow change
cost. Relative to r-m, a too-large single contribution implies a unit
forbiddance, a too-large pair implies a binary forbiddance, and among terms
whose price is at least floor((r-m)/(k+1))+1 at most k can hold. The latter is
encoded by the existing unweighted counting circuit. In no way do these
geometric deductions depend on floating point or optimization stopping status.

`pairbudget-flow-v1` appends hints after the original Lean CNF, so all physical
triple, group and pin clauses are unchanged. The new hint module is
`flow_budget24.py`. The micro-oracle `audit_flow_budget24.py` enumerates
184 feasible binary flows in 90 small networks and compares exact differences
against direct costs. It also recomputes and compares the SHA-256 of every
already registered formula (105 before the pilot). This regression is separate
from the actual model proof. Each newly accepted exclusion additionally has an
independent DRAT-trim verification against a from-scratch CNF, including a
determinant audit of all 50,120 arbitrary-slope forbidden triples. Ordinary
timeouts and partial trees do not exclude an anchor.

Use the same `drat_replay24.py` replay for the new model; the new module is
imported by the deterministic CNF generator only for its own model identifier.
