# Checkerboard 24×24 · y=4 singleton · R08

The exact moment node **(6,2138)** in diagonal profile **#187** is now
excluded: one verified integer residue-tag cut and two independently
verified DRAT traces. This raises the verified profile cover to **20/24**.
Four moment nodes and 62 complete y=4 diagonal profiles remain open; the
whole-board maximum is still either **36 or 37**. See the [report](REPORT.md)
and [complete continuation frontier](FRONTIER.json).

## Verify from a clean checkout

Materialize the pinned [R03](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/8fdb8ba92b5aa4eebd4f7322c856746580c8d296/24x24/runs/2026-12-19-astra-team-r03-singleton-y4),
[R04](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/7c69409ad3babf6750a698faf2c4f8fa5ecad172/24x24/runs/2026-12-19-astra-team-r04-singleton-y4-moments),
[R05](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/e6fe210a678872f8a398df6f41eb5efbf7bd2fa8/24x24/runs/2026-12-19-astra-team-r05-singleton-y4-tags),
[R06](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/cf5d9c1b001927baf6c1ceb0ad5c68b0f565e95a/24x24/runs/2026-12-19-astra-team-r06-singleton-y4-weighted),
and [R07](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/56d322055229f00875b1f857f878822db64001aa/24x24/runs/2026-12-19-astra-team-r07-recovery-singleton-y4)
proof archives in one replay checkout, retaining their 24x24/runs/ prefix.

From the directory containing these published R08 pieces:

    sha256sum -c PARTS.sha256
    cat checkerboard24-R08-axis-20of24-part01of01.zip.piece-* > checkerboard24-R08-axis-20of24-part01of01.zip
    sha256sum -c ARCHIVE.sha256
    unzip -q checkerboard24-R08-axis-20of24-part01of01.zip -d /path/to/the/same/replay-checkout
    cd /path/to/the/same/replay-checkout/24x24/runs/2026-12-19-astra-team-r08-singleton-y4-axis
    sha256sum -c SHA256SUMS
    python3 -B axis_r08.py --test
    OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 nice -n 19 python3 -B axis_r08.py --verify

The ZIP is 11,398,961 bytes with SHA-256
4fdfe9265a018e6ff6fb02e97cf251b66037cd991d34da6f9e45435b7cff1e2a.
It contains the exact integer records, original DRAT streams, metadata,
and the checker. The cold verification run returned 20/24 with both
DRAT proofs accepted. No SAT solver is required for verification.
