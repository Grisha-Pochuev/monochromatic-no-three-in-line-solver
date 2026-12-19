# R09 recovery checkpoint: d = 11 only

The cloud workspace reset after two old A/B comparisons. No cloud process or old R09 output files were present on recovery. Old stated shard outcomes 4, 5, 7, and 9 are not credited in the fresh audit absent actual replay logs. No old production work, valid 37, or global bound change is claimed. Published R07/R08 still prove exclusion of d <= 10 around the fixed away-anchor; they are not rerun here.

Restored algorithm from the exact published R08 source and retained original edits. The dependency commit is 2b3462b32f9a903d26c64c93617ccbe690dcb44d. The input geometry and C++ source pins are independently checked in audit.py. Fixtures reproduce literally every previously recorded integer counter. The separate Python geometry check verifies one actual triangle of pair conflicts plus eight disjoint edges, with 10 forced deletions in the graph versus a simple greedy matching of size 9.

For each fixed added exterior set, each original point lying on a line through two new points must be deleted, and each original pair with it collinear is a graph edge. The deletion set must be a vertex cover of the union. Original collinear triples are disjoint and must lose a point each. Exterior triples are checked separately with integer determinants. Any smaller valid deletion set can be padded to size 11 without reintroducing a forbidden triple.

The greedy packing bound combines still-unhit original triples (at cost one each) and a disjoint packing of graph triangles (cost two each) and graph edges (cost one each), after excluding forced vertices and the vertices of any reserved original triple. Mode 2 runs this extra check only if the existing matching bound reaches the current budget. The exact graph recursion begins only after explicitly hitting all original triples. A graph vertex with degree above budget is forced; at a leaf, choose its neighbour, exchanging with the leaf if necessary. Neither rule excludes all covers at some feasible cardinality, and the cache keys are exact, with each fixed graph in a fresh epoch.

## Continuation

Use a clean project tree containing the pinned R07 sibling. From this directory:

```sh
nice -n 19 g++ -O3 -std=c++17 shell11_kernel.cpp -o .shell11_kernel
nice -n 19 ./.shell11_kernel --fixture
nice -n 19 ./.shell11_kernel --board-fixture ../2026-12-19-astra-team-r07-construction/away-37.txt
python3 -B audit.py
```

Only one worker; run-range.sh guards it with an advisory lock, records scope/budget, and retains exact statuses. Old-shard replays 4,5,7,9 are only evidence recovery, never a new contribution. The planned production-only nonoverlapping ranges were [0,3], [6,6], [8,8], and [10,250]; see REPORT.md and NEXT.md for what actually ran and remained. When recovering an interrupted production, inspect the previous process and its manifest first, then use only actual unverified indices; do not start a parallel worker. Never credit UNKNOWN/unentered ranges. Do not enter lower shells nor extrapolate the local result to the global 24×24 problem.
