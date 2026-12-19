
# R09: exact y=4 singleton continuation, profile #187

This proof scope is even-parity normalisation, x=0 containing only
(0,4), with each of the other three edges containing exactly two points,
and the fixed profile #187 of the exact sum/difference diagonal words.
The seed is the published R08 commit 825ba3a698837fbaa6c5ea9962ac00d875618555
and its cold-verified 20-of-24 frontier. The four unexcluded moments
in that exact cover were (6,2122), (6,2118), (4,2124), and (6,2126),
in the order selected for this run. No past unpreserved partial proofs
were used.

## Verified result

This checkpoint excludes **4** new complete moment nodes, for
**24/24** in profile #187. There are
**61** unexcluded full diagonal profiles
at singleton y=4. The whole-board maximum is still either **36 or 37**.
The stage disposition is **complete R09 sweep over prescribed residue covers**.

| Exact moment | Full residue tag count | Exact integer cuts | Additional complete tag exclusions | Independent DRAT traces | Scope |
| --- | ---: | ---: | ---: | ---: | --- |
| (4, 2124) | 1 | 0 | 1 | 4 | closed |
| (6, 2118) | 6 | 0 | 6 | 6 | closed |
| (6, 2122) | 6 | 0 | 6 | 6 | closed |
| (6, 2126) | 2 | 0 | 2 | 5 | closed |

The counts are 0 exact weighted integer tag cuts and 15 additional
complete tag exclusions, with 21 independent DRAT traces. A tag
may have several leaf traces and exact propagation exclusions; partial
leaf refutations don't imply that tag is closed. Timeouts are UNKNOWN,
always retained with their complete normalized scope.

## Replay

Assemble the byte-matching R03–R08 proof archives in one clean checkout
with the 24x24/runs/ prefix and unpack every part of this package there.
From this run's directory use:

    sha256sum -c SHA256SUMS
    python3 -B run_r09.py --test
    OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 nice -n 19 python3 -B run_r09.py --verify

Python 3.10+ and a C compiler are needed to compile the independent
inherited drat-trim. For verification, neither Kissat nor SciPy is
needed. The script reopens the exact modular tag cover for each examined
moment, regenerates the canonical formula for each checked trace, and
validates that accepted refutations cover every claimed exact tag. It
compares the recovered proof scope against FRONTIER.json, never accepting
a timeout or missing trace as proof.

R08's small verified axis bits give the exact physical quotient counts
used for the first moments, squares, odd margins and mod-3 margins.
The threshold update is a'=a OR x and b'=b OR (a AND x), using exact
equivalences and the at-most-two capacity of each axis line. The proof
inputs differ from the earlier pointwise adder CNFs. If a compressed
complete tag still times out, the verified exact physical-line quota
splits it into all admissible optional subsets; each gets fresh propagation
and, if needed, a new certified solver input. This does not retry the
same CNF under a longer timeout.

The generator uses the same pinned upstream Kissat 4.0.4 source as R07/R08
and is limited to one low-priority serial process. Preserve predecessor
runs. FRONTIER.json lists the exact residual moments, and
PROFILE_FRONTIER.json lists every remaining diagonal profile of singleton y=4.
