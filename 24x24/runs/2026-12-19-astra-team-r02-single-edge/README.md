# Exact singleton proof: normalized y=20

The cover excludes 37 same-colour points with exactly `(0,20)` on the left edge and two points on each other edge, up to the applicable board isometries. It does **not** solve the full (24×24) board: its maximum remains **36 or 37**.

- [Proof and replay guide](PROOF-AND-REPLAY.md)
- [Exact cover manifest](COVER.json)
- [Trace regeneration plan](TRACE-PLAN.json)

The byte-identical 29,492,144-byte reproducibility archive is stored in five binary parts alongside this file. Download or clone this directory and run:

```sh
sha256sum -c PARTS.sha256
cat checkerboard24-singleton-y20-replay.zip.part-* > checkerboard24-singleton-y20-replay.zip
sha256sum -c ARCHIVE.sha256
mkdir replay-checkout
unzip -q checkerboard24-singleton-y20-replay.zip -d replay-checkout
cd replay-checkout/24x24/runs/2026-12-19-astra-team-r02-single-edge/y20-replay
python3 -B reproduce.py --full
```

Reproduction distinguishes checked proofs from structural diagnostics or solver status. The full run can take significant CPU time and temporary storage.
