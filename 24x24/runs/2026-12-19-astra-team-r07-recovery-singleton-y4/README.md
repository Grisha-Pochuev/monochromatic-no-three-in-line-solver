# Checkerboard 24×24 · y=4 singleton · R07 recovery

Seven lost certificates were reconstructed from their verified statements and independently checked from exact rebuilt inputs. The accepted frontier is now 19 of 24 moment nodes of profile #187, with 5 open. Profile #187 itself and 61 other y=4 profiles remain open. See the [report](REPORT.md) and [frontier](FRONTIER.json).

First materialize the immutable [R03](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/8fdb8ba92b5aa4eebd4f7322c856746580c8d296/24x24/runs/2026-12-19-astra-team-r03-singleton-y4), [R04](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/7c69409ad3babf6750a698faf2c4f8fa5ecad172/24x24/runs/2026-12-19-astra-team-r04-singleton-y4-moments), [R05](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/e6fe210a678872f8a398df6f41eb5efbf7bd2fa8/24x24/runs/2026-12-19-astra-team-r05-singleton-y4-tags), [R06](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/cf5d9c1b001927baf6c1ceb0ad5c68b0f565e95a/24x24/runs/2026-12-19-astra-team-r06-singleton-y4-weighted) archives in one replay checkout. Then reconstruct and verify these two byte-identical archives from the checked-in binary pieces:

```sh
sha256sum -c PARTS.sha256
cat checkerboard24-R07-recovery-19of24-part01of02.zip.piece-* > checkerboard24-R07-recovery-19of24-part01of02.zip
cat checkerboard24-R07-recovery-19of24-part02of02.zip.piece-* > checkerboard24-R07-recovery-19of24-part02of02.zip
sha256sum -c ARCHIVES.sha256
unzip -q checkerboard24-R07-recovery-19of24-part01of02.zip -d /path/to/the/same/replay-checkout
unzip -q checkerboard24-R07-recovery-19of24-part02of02.zip -d /path/to/the/same/replay-checkout
cd /path/to/the/same/replay-checkout/24x24/runs/2026-12-19-astra-team-r07-recovery-singleton-y4
sha256sum -c SHA256SUMS
OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 nice -n 19 python3 -B recover.py --verify
```
