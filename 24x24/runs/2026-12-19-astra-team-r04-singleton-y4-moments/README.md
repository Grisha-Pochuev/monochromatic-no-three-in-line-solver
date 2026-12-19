# Checkerboard 24×24, singleton y=4, R04 moment split

Eight of the 24 moment cases of profile #187 are independently excluded. Sixteen remain. This does not close #187, y=4, or the full board. See [report](REPORT.md) and [exact frontier](FRONTIER.json).

Download or clone the four binary parts here. First materialize the [published R03 replay inputs](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/8fdb8ba92b5aa4eebd4f7322c856746580c8d296/24x24/runs/2026-12-19-astra-team-r03-singleton-y4) by following that folder’s archive instructions. Then, from this R04 archive folder, run:

```sh
sha256sum -c PARTS.sha256
cat checkerboard24-R04-y4-moments-final.zip.part-* > checkerboard24-R04-y4-moments-final.zip
sha256sum -c ARCHIVE.sha256
unzip -q checkerboard24-R04-y4-moments-final.zip -d /path/to/the/same/replay-checkout
cd /path/to/the/same/replay-checkout/24x24/runs/2026-12-19-astra-team-r04-singleton-y4-moments
sha256sum -c SHA256SUMS
python3 -B axis_nodes.py --test
python3 -B moment_proof.py --verify 187
```
