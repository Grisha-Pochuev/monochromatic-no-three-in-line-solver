# Reproduce R07

`away-37.txt` is the frozen zero-based even-colour set from an old R01 heuristic trial, not a purported positive construction. The exact collinearity and deduplication check is:
```sh
python3 -B seed_audit.py | cmp - anchor.audit.json
```
For a full independent reconstruction of the earlier R01 overlaps, also pass `--prior old-witnesses` with the four older inputs named in `seed_audit.py`, materialized as in the published R04/R06 recipes. This optional comparison does not affect the native or reverse engines.

```sh
g++ -O3 -std=c++17 repair.cpp -o replay-repair
nice -n 19 timeout -s TERM 85 ./replay-repair away-37.txt 0 9 80 native.37.txt > native.log
# Only after the first real process has finished without a witness:
g++ -O3 -std=c++17 reverse_repair.cpp -o replay-reverse
nice -n 19 timeout -s TERM 60 ./replay-reverse away-37.txt 9 55 reverse.37.txt > reverse.log
python3 -B validate_run.py
```

For a shell of d replacements, retained cardinality and exterior cardinality are exactly (37-d) and (d). The two disjoint native hit obligations give exactly (inom{37}{d}-2inom{34}{d}+inom{31}{d}) eligible deletion masks; the count is checked against this formula. The reverse verifier does not enumerate deletion masks. For each chosen outside set, any pair of retained original points collinear with any outside point contributes an edge to the deletion-cover graph. One original point collinear with two outside points is a forced deletion. The spoiled triples in the original set are independent additional hit obligations. The selected outside points are checked for triples in the complement itself. These jointly partition all geometric triples and provide no global guarantee outside this anchor neighbourhood.

A timeout or nonzero exit is not exhaustion. A returned positive 37 must pass the direct 7,770-triple coordinate verifier, independently of both algorithms.
