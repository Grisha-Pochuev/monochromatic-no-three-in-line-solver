# Checkerboard 24×24 · singleton y=4 · R09

**Diagonal profile #187 is now excluded in its entirety.** The four remaining
moment nodes (6,2122), (6,2118), (4,2124), and (6,2126) close the profile's exact
24-node cover. R09 independently replayed 21 DRAT traces for the 15 exact tags;
two broad timeouts became exhaustive four-leaf splits, not exclusions on their
own. The final cold replay from the shipped archive passed for all 21 traces.

This is only one of the singleton y=4 profiles. The
[remaining-profile ledger](PROFILE_FRONTIER.json) lists **61 other open
profiles**, not a closed y=4 case. The whole-board maximum is unchanged,
**36 or 37**. See [the report](REPORT.md) and [the exact moment frontier](FRONTIER.json).

## Verify from a clean checkout

Materialize the pinned [R03](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/8fdb8ba92b5aa4eebd4f7322c856746580c8d296/24x24/runs/2026-12-19-astra-team-r03-singleton-y4),
[R04](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/7c69409ad3babf6750a698faf2c4f8fa5ecad172/24x24/runs/2026-12-19-astra-team-r04-singleton-y4-moments),
[R05](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/e6fe210a678872f8a398df6f41eb5efbf7bd2fa8/24x24/runs/2026-12-19-astra-team-r05-singleton-y4-tags),
[R06](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/cf5d9c1b001927baf6c1ceb0ad5c68b0f565e95a/24x24/runs/2026-12-19-astra-team-r06-singleton-y4-weighted),
[R07](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/56d322055229f00875b1f857f878822db64001aa/24x24/runs/2026-12-19-astra-team-r07-recovery-singleton-y4),
and [R08](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/825ba3a698837fbaa6c5ea9962ac00d875618555/24x24/runs/2026-12-19-astra-team-r08-singleton-y4-axis)
proof archives in one replay checkout, retaining their 24x24/runs/ prefix.

From the directory containing these published R09 pieces:

    sha256sum -c PARTS.sha256
    cat checkerboard24-R09-axis-24of24-part01of01.zip.piece-* > checkerboard24-R09-axis-24of24-part01of01.zip
    sha256sum -c ARCHIVE.sha256
    unzip -q checkerboard24-R09-axis-24of24-part01of01.zip -d /path/to/the/same/replay-checkout
    cd /path/to/the/same/replay-checkout/24x24/runs/2026-12-19-astra-team-r09-singleton-y4-axis-remaining
    sha256sum -c SHA256SUMS
    python3 -B run_r09.py --test
    OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 nice -n 19 python3 -B run_r09.py --verify

The ZIP is 73,264,981 bytes with SHA-256
5c9aae01fe44145b15014838dcdb339d26505d7fd647f4ec63e4e4479c4e6d40.
It contains all exact cover records, raw DRAT traces compressed losslessly,
audit metadata, and the checking code. Verification needs Python 3.10+ and
a C compiler, not a SAT solver.
