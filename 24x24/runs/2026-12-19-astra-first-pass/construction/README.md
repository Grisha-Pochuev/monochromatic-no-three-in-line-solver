# 24 × 24 monochromatic no-three-in-line: construction run

**19 December 2026. Bounds remain 36–37.** No valid 37-point configuration was found, and none of these restricted searches proves that the global maximum is 36. Every reported arrangement uses one colour. Coordinates are zero-based, and every straight line counts, not just rows, columns or diagonals.

## Verified lower-bound examples

The [three coordinate files](witnesses/) each contain 36 distinct even-colour cells. They are pairwise inequivalent under the eight board isometries, and none is equivalent to [Max Cohen's published example](https://github.com/cohenmax95/checkerboard-no-three-in-line-n24/blob/v1.1.0/construction_p0_36.json). Their largest overlaps with that example, after all board isometries, are respectively 9, 7 and 12. The two affine examples use data from [Achim Flammenkamp's classical census](https://wwwhomes.uni-bielefeld.de/achim/no3in/table.html). The third was found in the stochastic search in this run.

| File | Origin |
| --- | --- |
| [flammen19-crop-36.txt](witnesses/flammen19-crop-36.txt) | Order 19, class `iden`, line 22,323 (one-based); map `(u,v) → (u+v,u−v)`, retain the 24-square beginning at `(6,−12)`, subtract its origin. |
| [flammen18-rotated-36.txt](witnesses/flammen18-rotated-36.txt) | Order 18, class `iden`, line 18,750; same map, square beginning at `(5,−12)`, then reflect the resulting first coordinate `x → 23−x`. |
| [stochastic-36.txt](witnesses/stochastic-36.txt) | Search seed 20261221; removing one cell meeting both bad triples of a 37-point trial gave a valid 36. |

Quick check, without network, compiler or Python dependencies:

```sh
python3 verify.py
```

This checks all 7,140 triple determinants of each set. It also checks the stated pairwise overlaps between the three included sets. A separate exact certificate replay with Cohen's original file is described in [REPRODUCE.md](REPRODUCE.md).

## Restricted exclusions, not a global upper bound

1. Any possible set of 37 has **no nonidentity board symmetry**. Only the transpose symmetry on the even colour could support an odd-sized set; we exhausted its possibilities with two independent integer implementations. The two colours are equivalent by a board reflection.
2. A possible 37 can overlap Cohen's 36 in **at most 24 cells** and each of the three other examples in **at most 25**, even after a board isometry. Exact deletion radii were 11 and 10 respectively. For any nonzero integer translation (permitting cropping) of any of the four examples, the overlap is at most **28**. The latter calculation checked 7,328,232 deletion choices before completing the retained sets.
3. No 37 can be assembled from the union of any two of those four sets after independently orienting them on the board. All **36** nontrivial same-colour unions have exact optimum 36. Each has a short rational certificate in [mix-two-certificates.json](mix-two-certificates.json); an independent exhaustive brancher agreed. This does not exclude using a larger pool of points.
4. Conditional only on the completeness of the published classical census, if `E` is any extremal classical order-18 or order-19 set, every nonsingular real affine image of `E` overlaps any possible monochromatic 37 in **at most 31** cells. Two independent generators and two independent completion checks were used. See [AFFINE.md](AFFINE.md).
5. For the four starting sets, allowing swaps of at most five points at a time while keeping 36 points does not lead out of four small components. Cohen's component has three examples connected by one-point swaps; each of the other components is a singleton under this rule. This is a local statement, not an obstruction to distant 36s or 37s.

The closest heuristic trial of size 37 still had one collinear triple. It is not a witness. See the [run journal](RUN.json) and [replay guide](REPRODUCE.md) for precise counts, inputs and limitations. The baseline 36–37 bound is due to [Max Cohen](https://github.com/cohenmax95/checkerboard-no-three-in-line-n24/tree/v1.1.0). Background on the monochromatic problem: [Aujla, Prellberg and Sandhu](https://arxiv.org/abs/2609.12340). This is a reproducibility record, not a claim of priority for the lower bound.
