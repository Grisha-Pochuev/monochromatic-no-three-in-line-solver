# Checkerboard 24×24, singleton y=4, R06 weighted bounds

Two more moment nodes are excluded: (4,2116) and (4,2128). Profile #187 remains open with 12 of 24 nodes. See [report](REPORT.md) and [exact frontier](FRONTIER.json).

First reconstruct [R03](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/8fdb8ba92b5aa4eebd4f7322c856746580c8d296/24x24/runs/2026-12-19-astra-team-r03-singleton-y4), [R04](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/7c69409ad3babf6750a698faf2c4f8fa5ecad172/24x24/runs/2026-12-19-astra-team-r04-singleton-y4-moments), and [R05](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/e6fe210a678872f8a398df6f41eb5efbf7bd2fa8/24x24/runs/2026-12-19-astra-team-r05-singleton-y4-tags) in one replay checkout. Download or clone the four R06 parts and run:

```sh
sha256sum -c PARTS.sha256
cat checkerboard24-R06-y4-weighted.zip.part-* > checkerboard24-R06-y4-weighted.zip
sha256sum -c ARCHIVE.sha256
unzip -q checkerboard24-R06-y4-weighted.zip -d /path/to/the/same/replay-checkout
cd /path/to/the/same/replay-checkout/24x24/runs/2026-12-19-astra-team-r06-singleton-y4-weighted
sha256sum -c SHA256SUMS
python3 -B test_weighted_exact.py
python3 -B weighted_tags.py --verify --rerank
python3 -B weighted_sat.py --verify
```
