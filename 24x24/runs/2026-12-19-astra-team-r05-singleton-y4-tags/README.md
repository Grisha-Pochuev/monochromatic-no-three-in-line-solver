# Checkerboard 24×24, singleton y=4, R05 residue tags

Two further moment nodes are independently excluded. Profile #187 now has 14 of 24 nodes open. See [report](REPORT.md) and [exact frontier](FRONTIER.json).

In one replay checkout, first reconstruct the [R03](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/8fdb8ba92b5aa4eebd4f7322c856746580c8d296/24x24/runs/2026-12-19-astra-team-r03-singleton-y4) and [R04](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/7c69409ad3babf6750a698faf2c4f8fa5ecad172/24x24/runs/2026-12-19-astra-team-r04-singleton-y4-moments) archives as directed in their folders. Then download or clone the two R05 parts and run:

```sh
sha256sum -c PARTS.sha256
cat checkerboard24-R05-y4-tags.zip.part-* > checkerboard24-R05-y4-tags.zip
sha256sum -c ARCHIVE.sha256
unzip -q checkerboard24-R05-y4-tags.zip -d /path/to/the/same/replay-checkout
cd /path/to/the/same/replay-checkout/24x24/runs/2026-12-19-astra-team-r05-singleton-y4-tags
sha256sum -c SHA256SUMS
python3 -B tag_proof.py --verify
```
