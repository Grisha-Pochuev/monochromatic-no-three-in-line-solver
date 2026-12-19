# Reproduce R05 independently

The source hashes and precise restrictions are in `inputs/manifest.json`. These pinned files suffice with published R03 and R04 beside this directory; `pin_r05.py` is an optional reconstruction from the sibling proof working slices, requiring their exact records. The sibling compressed data are transported here as ordinary ASCII with an independent uncompressed hash. No executable binary is needed.

```sh
python3 -B search_r05.py --run audit --seed 20261346 --audit-only
R02=../2026-12-19-astra-team-r02-construction
R03=../2026-12-19-astra-team-r03-construction
nice -n 19 python3 -B search_r05.py --run global --seed 20261346 --phase exact --focus global \
  --seconds 240 --chunk 83 --hint "$R02/r02-global.near.txt" > global.log
# Only after the first actual process ends without a solution or an UNSAT requiring audit:
nice -n 19 python3 -B search_r05.py --run lazy --seed 20261347 --phase lazy --focus no-corner \
  --seconds 240 --chunk 83 --hint "$R03/restricted-lazy/best-trial.txt" > lazy.log
```

All cells are zero-based even parity. In the zero-corner all-two class, each side has exactly one selected pair among its 55 possibilities. Its six index bits are obtained from that unique pair, with the right/top indexes ordered using coordinate reversal as in the source bridge. The 24 bits feed the BDD in left/right/bottom/top order. Internal constraints implement `node = bit ? high : low`: these equations alone never restrict an assignment outsiders can extend by assigning the internal nodes. The pair-index implications and required true root are both gated by all-two/no-corner. The 280 four-cell clauses share exactly this gate. Their possible literal frames were checked against the independently transferred bridge table; BDD accept/reject semantics were compared against its direct lookup, including padding. The size-37 modular gate is a distinct predicate.

Nothing but a 37 satisfying exact pairwise distinctness, common colour, board bounds and all 7,770 triple determinants counts as a construction. For any proposed result:
```sh
python3 -B "$R02/verify_candidate.py" global/solution37.txt
```
If produced by the lazy phase, use `lazy/solution37.txt`. A deployment or successful process exit does not mean model satisfiability or a mathematical proof.

After both stages complete without a solution or an independently pending global solver result, the optional separate diagnostic replay is:
```sh
nice -n 19 python3 -B post_probe_r05.py > post-probe.log
python3 -B verify_snapshot.py
```
Only concurrence of the native exact fibre exhaustor and independently formulated all-line PB UNSAT qualifies as a new conditional four-word exclusion. Cold metadata replay reproduces `replay.audit.json` byte for byte with the supplied finished logs.
