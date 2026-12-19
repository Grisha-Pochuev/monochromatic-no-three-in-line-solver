# Checkerboard 24×24 · singleton y=4 · R10

This run excludes **diagonal profile #274 in its entirety (16/16 moments)**.
The exact cover of 50 moment/tag pairs was exhausted by seven integer
moment cuts covering 16 pairs, 32 additional integer tag cuts, and two
independently checked DRAT traces. This excludes only #274. The
[frontier](FRONTIER.json) lists **60 remaining y=4 profiles**, and the
whole-board maximum is unchanged: **36 or 37**.

The [complete ranking](RANKING.json) predicts exact-cover workload for
all 61 profiles left by R09. Profiles #274 and #201 tied at 50 admitted
moment/tag pairs; #274 had 16 rather than 17 moments and was selected by
the stated tie-break. #201 was not checked for feasibility in this run.

## Cold replay

Follow the pinned [R09 replay guide](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/fc3f069c1d463d3c3fd73ce4fdc28a1904b10443/24x24/runs/2026-12-19-astra-team-r09-singleton-y4-axis-remaining)
to assemble the R03–R09 archives in one clean checkout with their
24x24/runs/ prefixes. From the directory containing these R10 pieces:

    sha256sum -c PARTS.sha256
    cat checkerboard24-R10-profile274-part01of01.zip.piece-* > checkerboard24-R10-profile274-part01of01.zip
    sha256sum -c ARCHIVE.sha256
    unzip -q checkerboard24-R10-profile274-part01of01.zip -d /path/to/the/same/replay-checkout
    cd /path/to/the/same/replay-checkout/24x24/runs/2026-12-19-astra-team-r10-singleton-y4-min-cover
    sha256sum -c SHA256SUMS
    python3 -B solve_r10.py --test
    OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 nice -n 19 python3 -B solve_r10.py --verify
    OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 nice -n 19 python3 -B rank_r10.py --verify

The final archive is 16,501,737 bytes with SHA-256
735983d101d5734e19020cd2e21749d7889967c39d246d718df6b9353a57bc88.
It contains the complete mathematical proof and both original DRAT
streams, compressed losslessly. Cold proof and rank replays both passed.
Python 3.10+ and a C compiler are needed to verify, but not a SAT solver.
