# Checkerboard 24×24, singleton y=4, round R03

This round independently excludes eight more diagonal profiles; 62 remain for this singleton position. It does not close y=4 or the full board. See [report](REPORT.md) and [exact frontier](FRONTIER.json).

To reconstruct the exact archive from a clone or download of both parts:

```sh
sha256sum -c PARTS.sha256
cat checkerboard24-R03-y4-verified.zip.part-* > checkerboard24-R03-y4-verified.zip
sha256sum -c ARCHIVE.sha256
mkdir replay-checkout
unzip -q checkerboard24-R03-y4-verified.zip -d replay-checkout
cd replay-checkout/24x24/runs/2026-12-19-astra-team-r03-singleton-y4
sha256sum -c SHA256SUMS
python3 -B verify_r03.py --verify-geometry
```
