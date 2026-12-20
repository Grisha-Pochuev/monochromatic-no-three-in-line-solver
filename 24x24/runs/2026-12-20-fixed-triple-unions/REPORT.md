# Fixed-orientation triple unions on the 24×24 checkerboard

All four pools below have maximum **36**. This does **not** close 24×24, whose bound remains **36–37**. This result uses the four published witnesses in their displayed coordinates only; it does not cover independent rotations, reflections, translations, or other starting points. The all-four 112-point union was not resolved, and no credit is taken for the capped trial.

| Witnesses (0 Cohen, 1 crop, 2 rotated crop, 3 stochastic) | Sites | Nodes | Exact leaves |
| --- | ---: | ---: | ---: |
| 1, 2, 3 | 87 | 35 | 18 |
| 0, 1, 3 | 89 | 67 | 34 |
| 0, 1, 2 | 90 | 115 | 58 |
| 0, 2, 3 | 94 | 85 | 43 |

Inputs in order: Max Cohen's v1.1.0 [construction_p0_36.json](https://github.com/cohenmax95/checkerboard-no-three-in-line-n24/blob/d58f141730751262335cebf8cf9e3b673a9239c0/construction_p0_36.json), followed by Grisha's `flammen19-crop-36.txt`, `flammen18-rotated-36.txt`, and `stochastic-36.txt` from the [pinned witnesses directory](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/tree/07d1f9c6e1e599e634676f6fd3be1e25d127ebe2/24x24/runs/2026-12-19-astra-first-pass/construction/witnesses). No rotation, reflection, shift or heuristic sampling.

## Reproduction and verification

With Node.js, run:

```sh
node replay.mjs construction_p0_36.json flammen19-crop-36.txt flammen18-rotated-36.txt stochastic-36.txt
```

Set `EMIT_CERTS=1` to export the verified leaf trees. The floating-point LP merely proposes coverage weights. The exact checker verifies collinearity by integer determinants, checks candidate availability and total capacity by integer inequalities, and checks that every internal split has both children. Each pool contains one of the checked original 36-point witnesses. The previously documented two-witness checks are a separate result.

Future searches need not repeat these unchanged pools. The unexplored four-way pool, genuinely different starting points, and global upper-bound work are separate continuation options.
