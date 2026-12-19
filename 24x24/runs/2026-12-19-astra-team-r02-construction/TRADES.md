# Minimal exchanges preserving the four checkerboard projections

Let the four projections be the signed occupancy counts in each row, column, sum diagonal and difference diagonal. If two sets have the same four projections, color their set differences positive and negative. Every positive point lies on four lines, each containing at least one negative point. Those four negatives are distinct because two different lines through the same positive point meet nowhere else. Thus a nontrivial exchange must replace at least **four** cells.

For an exchange of size four, this same argument in both colours gives four disjoint perfect matchings between the positive and negative points. Put the row matching equal to the identity by labeling the negative points. Write positive point i as `(x_i,y_i)` and the corresponding negative point i as `(x_i,y_{p(i)})`. Its sum and difference diagonals match positive points `s(i)` and `t(i)` respectively, and `i,p(i),s(i),t(i)` must be distinct for each i. The equations are
```text
x_i + y_{p(i)} = x_{s(i)} + y_{s(i)}
x_i − y_{p(i)} = x_{t(i)} − y_{t(i)}.
```
After setting `x_0=y_0=0` by translation, there are just 24 valid permutation systems. Exact elimination in [trade_classify.py](trade_classify.py) yields only the zero configuration for 18. The remaining six are obtained from one another by simultaneous relabeling, and their common 2-parameter geometry is:
```text
positive: (0,0), (b−a,a+b), (b,a), (−a,b)
negative: (0,a+b), (b−a,0), (b,b), (−a,a)
```
The positive four points form a tilted square with side vectors `(b,a)` and `(−a,b)`. The negatives are its reflection in the horizontal line through its centre. Parameters `a,b` must be nonzero and `a≠±b` to avoid coincidence between the two squares, and the coordinate span in both directions is `|a|+|b|`. For integral even-colour cells `a≡b (mod 2)`, with the overall translation having even parity.

There is a closed counting check. For fixed unordered positive lengths `u<v` of the two integer components, the exchange in its axis-aligned bounding square is fixed up to swapping its two members; changing component order or signs does not give a new unordered pair. This is also verified by the enumerator. If `u+v=2m` there are `m−1` possible length pairs and `(24−2m)^2/2` placements of the required corner parity. Thus the total is `2 sum_{m=2}^{11} (m−1)(12−m)^2 = 2,420`.

Enumerating the finitely many admissible parameters and translations gives **2,420 exchanges** on the even colour of the 24 × 24 board, identifying an exchange with its reverse but not quotienting by board symmetry. The count on the odd colour is identical. The stand-alone test uses exact rational elimination, then independently checks every literal exchange for distinct cells, board, colour, four projection identities, and valid four-point squares. Replay:

```sh
python3 -B trade_classify.py
```

This characterizes the minimal exchanges in a fixed four-projection family. It does **not** show that arbitrary feasible sets in that family are joined by these exchanges: the intermediate sets must still be binary and collision-free in every other direction. Nor does it settle the target value 37.

## Exactly five replacements cannot preserve all four directions

For five added and five removed distinct points, in each direction the equal line counts give a perfect matching of positive with negative points. Matchings in two different directions are disjoint, since two distinct points cannot share two different lines through either point. As before choose the row matching as the identity, anchor `x_0=y_0=0`, and write the same equations as above with five labels instead of four. There are exactly 1,344 systems of the three remaining matchings. Exact rational elimination leaves 384 zero-dimensional anchored kernels and 960 one-dimensional ones. In every case at least one pair of the ten coordinate expressions is identical, ruling out ten distinct cells. A separate integer row-space test verifies that the two corresponding coordinate equalities are implied by each system. Replay: `python3 -B trade_five_no.py`.

This statement holds for finite distinct point sets in the real plane and thus also on either checkerboard colour. The next possible nonzero size after four really is six: a six-exchange example already fits on one colour of a 6 × 6 board:
```text
U: (0,2) (1,5) (2,4) (3,1) (4,0) (5,3)
V: (0,4) (1,3) (2,0) (3,5) (4,2) (5,1)
```
Both six-point sets are individually no-three-in-line and have identical four projections; the same replay checks these properties. No claim is made here about connectivity using only four and six replacements.
