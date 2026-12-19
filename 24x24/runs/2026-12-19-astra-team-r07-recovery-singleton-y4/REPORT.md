# Singleton y=4, profile 187: restore lost R07 certificates

The cloud interruption made the original R07 workspace and its local-only
snapshots unavailable. This is a finite recovery of seven precisely listed
moment nodes, not a new exclusion of any other node. The already-published
R06 frontier at cf5d9c1b001927baf6c1ceb0ad5c68b0f565e95a is its only accepted
start (12/24). The previous R07 successes are not counted without fresh
mathematical proof. We do not rerun cases already excluded in R03–R06.

Run this together with matching extracted R03–R06 proof archives as sibling
directories. The pinned R06 files and R03–R06 archive digests were checked.
Any condition marked UNKNOWN is still open; the whole board remains 36–37.

Reproduction from this directory:

    sha256sum -c SHA256SUMS
    OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 nice -n 19 python3 -B recover.py --verify

The verifier recomputes each exact weighted box and regenerates the canonical
DIMACS for all accepted groups, validates compressed and raw trace hashes,
and checks the actual DRAT with the independently built checker. It then
compares these exact results with FRONTIER.json. Run normal Python with
assertions enabled and a C compiler available.

For generation, the solver used is Kissat 4.0.4, commit
8af8e56f174b778aef3aa45af9f739b2a5f492c2; the source archive SHA-256 is
9268b6daaf76ea34ea9da503338beddc5539eb783d1a83a37a7af2a028f3b236.
The exact mathematical replay has no dependency on Kissat or SciPy.
Generation command substitutes the local solver path via the following:

    OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 nice -n 19 python3 -B recover.py --solver "$KISSAT" --seconds 45

All 15 regenerated canonical DIMACS input digests matched the corresponding
original logged R07 digests in their original order. This agreement is
a regeneration diagnostic only; the mathematical claim uses the retained
fresh independent proof checks. There are 11 strict integer residue-tag
cuts and 20 further excluded tags covered by 15 reconstructed DRAT traces.

After this recovery the five unexcluded moment nodes are (4,2124),
(6,2118), (6,2122), (6,2126), and (6,2138). Prior local partial results
inside these five were outside the prescribed recovery and are not assumed.


## Scope validated in this checkpoint

- Published base: 12 of 24 moment nodes in profile 187.
- Freshly reconstructed and checked: 7 of the seven prescribed nodes.
- Exact total supported by the retained bytes: **19/24**.
- Consequently profile 187 and the other 61 surviving y=4 profiles are
  **still open** (62 in total). The whole-board maximum is 36 or 37.
- Run state: prescribed recovery sweep finished. No publication or extension to a different
  checkerboard case follows from this checkpoint.

| Moment | Exact integer tag cuts | Replayed DRAT tags | Traces | Unexcluded tags |
| --- | ---: | ---: | ---: | ---: |
| (4, 2112) | 0 | 3 | 2 | 0 |
| (4, 2120) | 0 | 2 | 2 | 0 |
| (4, 2132) | 0 | 3 | 2 | 0 |
| (6, 2110) | 0 | 3 | 2 | 0 |
| (6, 2114) | 2 | 1 | 1 | 0 |
| (6, 2130) | 5 | 4 | 3 | 0 |
| (6, 2134) | 4 | 4 | 3 | 0 |

The portable continuation is FRONTIER.json, with every non-excluded
node outside the validated subset retained. For still-unknown tags,
use a new exact case split rather than giving the prior formula more
time without justification. Checkpoint solver limits do not prove
any exclusion. If the certificate archive has multiple parts, unpack
all parts in the same checkout preserving the 24x24/runs prefix.
