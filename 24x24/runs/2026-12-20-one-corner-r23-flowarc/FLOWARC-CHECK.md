# Exact forced-switch cost in a diagonal transport relaxation

Scope: exactly one eligible corner and two selected points on every edge on
one colour of the 24×24 board, after both diagonal occupancy words are fixed.
See FLOW-CHECK.md for the fixed-size weight identity and feasible integer
reference transport x0 of cost m.

For a physical cell change represented by residual directed arc u→v with
nonnegative reduced price r(u,v), the least possible additional point-excess
cost among transports making this change is

`r(u,v) + dist(v,u)`,

where the distances use the same nonnegative residual arc prices. No return
path means the change is impossible in the diagonal transport relaxation.
A shortest return path can be taken simple; combined with the target arc it
is a feasible unit alternating cycle. Conversely every integral deviation
circulation containing the target arc decomposes into directed cycles, one
containing that arc, and the other cycles have nonnegative costs. Therefore
the expression is both a rigorous lower bound and attained whenever finite.

If this exact cost alone exceeds the residual budget, the physical change
is forbidden. If together with one independently charged nonnegative axial
vacancy term it exceeds that budget, the two literals cannot both hold.
Never sum the two individual forced-switch costs of different physical
changes, because their transport cycles may coincide.

The solver adds these implications after the code of pairbudget-flow-v1,
under model pairbudget-flowarc-v2. No new auxiliary variables are required.
The verifier recomputes min-cost b-flow, its integer potentials and exact
shortest paths. The executable auditor audit_flowarc24.py compares all
individual switches in its tiny instances against exhaustive enumeration,
checks the SHA of every older DIMACS formula, and checks that v2 extends
the unchanged v1 prefix. This is separate from DRAT verification on actual
remaining keys. Timeouts give no exclusions.
