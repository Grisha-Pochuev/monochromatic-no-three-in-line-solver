# R04: distinct moment-support continuation on the 62 wide singleton y=4 profiles

R03 H2 is closed and immutable. This separate run references its complete checksummed input copy under `prior/` (eight verified profiles are excluded from the new search). The target remains only the 37-point normalized even-parity singleton (0,4); broad board interval 36–37.

Initial continuation diagnostic: a finite per-axis DP tracks vacancy sum 11, first moment, square moment, odd vacancies, exact mod-3 margins, and three independent integer cost bounds. It recombines X/Y tags only through the exact affine mod-3 table and the joint point-slack lower bounds. For each admitted pair (odd vacancy count, X square moment) it independently records every possible occupancy for every line. The selected first profile 187 has 24 nodes; the best diagnostic box contains 158 points (out of the previous 250), and the combined root rows tightened 21 bounds. That is not an exclusion. The first R04 proof round enumerates every such conditioned node, validates linear cuts exactly, and keeps or refutes only the residual gate cover. Work stays on one low-priority CPU.

The released immutable predecessor is [R03 H2 at public commit 8fdb8ba](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/8fdb8ba92b5aa4eebd4f7322c856746580c8d296/24x24/runs/2026-12-19-astra-team-r03-singleton-y4). In a repository checkout the R04 verifier can use that sibling path directly, after every inherited file matches the recorded manifest; a standalone transfer may instead place the same files in an included `prior/` folder. This proof method does not alter the predecessor.

Final round details: the version-3 batch containing (4,2108), (4,2148), (6,2150), and (8,2120) was independently DRAT-checked and rechecked from its rebuilt DIMACS and original compressed archive. The next four-node batch on (4,2100), (6,2102), (6,2106), and (6,2142) timed out after 75 seconds; that is not an exclusion. The materially different version-4 singleton tests then certified (4,2100) and (6,2102), each with an independently accepted and repeated DRAT. Version 4 asserts the exact occupancies of all nine mod-3 tiles and all six margins, conditioned on an admitted joint tag. The original two complete integer cuts are (8,2128) and (8,2136). Structural work and timeouts do not enter the accepted eight-node total.

Next start with the actual unresolved nodes (6,2106) and (6,2142), as separate version-4 calls, rather than rerunning the failed common group. The reproducible solver command is `python3 -B moment_proof.py 187 --encoding 4 --batch 1 --batches 2 --seconds 45 --solver /path/to/kissat`. Ordinary verification never trusts a resume memo; the checkpoint does not ship one.


## Verified checkpoint

For profile #187, the checked exhaustive moment partition has 24 nodes:
**2** were excluded by exact integer certificates and **6** by independently
accepted DRAT in the exact gated DIMACS. **16** nodes are still unexcluded.
This is not an exclusion of the entire S/D profile.
The remaining normalized singleton y=4 profile count is **62**.
The whole-board interval remains **36–37**. The previously closed normalized y=20 case is untouched.

Check the SHA-256 manifest from this directory. With the published R03 sibling
in the same repository (or the same SHA-locked R03 files under `prior/`),
run:

```sh
sha256sum -c SHA256SUMS
python3 -B axis_nodes.py --test
python3 -B moment_proof.py --verify 187
```

Verification is integer-only apart from invoking the bundled upstream
DRAT-trim source from the inherited R03 package (compiled with GCC).
Every included accepted compressed trace is tied to exact DIMACS, raw and
compressed digests. Sparse synthetic fixture checks test the conditional
support enumerator independently, but are not puzzle proofs on their own.

For continuation use only `unexcluded_moment_nodes` in `FRONTIER.json`.
Keep exact gate sets and record time-limited attempts as UNKNOWN; the
verifier will never count one. Smaller batches and the version that pins
exact conditional mod-3 tile occupancies are available for remaining
nodes; the optional proof generator is not used for verification.
