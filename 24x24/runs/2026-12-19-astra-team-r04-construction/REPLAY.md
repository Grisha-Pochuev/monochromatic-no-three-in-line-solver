# Reproduce the modular-verification round
Inputs are the ten verified size-36 point files in the already published R02 construction tree, using its manifest at public commit `52f4e739b2bced68bd5b863c898111e3780c45e7`. The inputs are computational controls, not priority claims. Every one independently satisfies 7,140 exact determinants.

```sh
R=../2026-12-19-astra-team-r02-construction
python3 -B verify_cases.py
for f in "$R"/*witness.txt "$R"/progression/*.36.*.txt; do
  python3 -B "$R/verify_candidate.py" "$f" --size 36
done
g++ -O3 -std=c++17 residue_rebuild.cpp -o replay-residue
nice -n 19 ./replay-residue residue 20261341 300 50000 \
  "$R"/*witness.txt "$R"/progression/*.36.*.txt > residue.log
python3 -B verify_cases.py residue.cases.log
nice -n 19 python3 -B verify_cases.py residue.cases.log --independent 12 --seconds 8 > residue-audit.log
```

All prior heavy searches must be stopped before this sequence; run commands sequentially. New variant `--independent` uses standard all-line Z3 cardinalities with every fixed residue cell asserted true/false, independent of the C++ include/exclude and weighted pruning. A case may be counted as independently excluded only if the independent checker also returned UNSAT. If a valid 37 appears in either solver, retain its coordinate file, stop the sequence, and check it directly:
```sh
python3 -B "$R/verify_candidate.py" residue.37.txt
```
The raw case list records literal fixed cells, canonical mask, state, and visit count. This is an exact record of these finite restricted checks, not a certificate that all possible fixed cells were covered.

## Expanded exact reconstruction

The four older 36 inputs supplement the three inequivalent R02 data files; the remaining seven R02 control files had duplicate literal board sets. Three older inputs are in the first-pass construction `witnesses/` directory. The fourth is Max Cohen's original [construction_p0_36.json at v1.1.0](https://github.com/cohenmax95/checkerboard-no-three-in-line-n24/blob/v1.1.0/construction_p0_36.json), not copied in this folder. Save that public JSON locally and prepare the exact files with:
```sh
python3 -B prepare_modular_inputs.py --cohen construction_p0_36.json --out old-witnesses
R=../2026-12-19-astra-team-r02-construction
RESIDUE_EXHAUSTED_LEDGER=residue.cases.log nice -n 19 ./replay-residue \
  residue-v2 20261343 300 200000 "$R"/*witness.txt \
  old-witnesses/{published36,flammen36,flammen18-36,multi-series.36.12}.txt > residue-v2.log
nice -n 19 python3 -B verify_cases.py residue-v2.cases.log --independent 26 --seconds 6 > residue-v2-audit.log
```

The V3 method uses 20 already recorded 37-point *invalid full trials*. Only their internally exact collinearity-free residue fragments, or fragments made clean by one internal deletion, enter the new bank. The complete trial files are not treated as witnesses. Check their hashes before using them:
```sh
sha256sum -c relaxed-v3.sha256
cat residue.cases.log residue-v2.cases.log > prior.cases.log
RESIDUE_EXHAUSTED_LEDGER=prior.cases.log RESIDUE_SKIP_UNFINISHED=1 RESIDUE_RELAXED_LIST=relaxed-v3.sources \
  nice -n 19 ./replay-residue residue-v3 20261344 300 80000 "$R"/*witness.txt \
  old-witnesses/{published36,flammen36,flammen18-36,multi-series.36.12}.txt > residue-v3.log
nice -n 19 python3 -B verify_cases.py residue-v3.cases.log --independent 26 --seconds 6 > residue-v3-audit.log
python3 -B merge_audit.py
```

Both narrow sweeps deduplicate under all even-colour board isometries. V2 can retry the five unresolved pilot cases, and not the 26 native-exhausted cases; V3 skips all earlier tested cases, even those then UNKNOWN, to spend this phase on new skeletons. Those skipped UNKNOWN cases do not count as exclusions. No tests here fix a whole S or D word or assert the completeness of the modular skeleton collection.

V4 is a deeper pass over *only* the previous unresolved scopes, reusing the larger V3 source bank. It skips every native-exhausted key from the 271 prior unique keys and does not inflate the number of unique scopes when an UNKNOWN is revisited:
```sh
cat residue.cases.log residue-v2.cases.log residue-v3.cases.log > exhausted-v4.source
RESIDUE_EXHAUSTED_LEDGER=exhausted-v4.source RESIDUE_RELAXED_LIST=relaxed-v3.sources \
  nice -n 19 ./replay-residue residue-v4 20261345 180 400000 "$R"/*witness.txt \
  old-witnesses/{published36,flammen36,flammen18-36,multi-series.36.12}.txt > residue-v4.log
nice -n 19 python3 -B verify_cases.py residue-v4.cases.log --independent 12 --seconds 7 > residue-v4-audit.log
python3 -B merge_audit.py
```

Cold metadata replay: run `python3 -B merge_audit.py` from the saved directory and compare the output to `merged.audit.json`; this reconstructs every stored fixed range, checks canonical duplicates and validity of all retained points, and binds the log hashes, without using native close statuses as a mathematical theorem for the board. The actual solver replay is available separately from the original point inputs. Max Cohen's original dataset is linked above under its [MIT notice](https://github.com/cohenmax95/checkerboard-no-three-in-line-n24/blob/v1.1.0/LICENSE); no raw vendor input is included.

Finish the independent all-line two-class checks and prepare the verified exclusions for a later size-37 solve:
```sh
nice -n 19 python3 -B complete_pair_audit.py > complete-pair-audit.log
python3 -B merge_audit.py > merged.audit.json
python3 -B verified_nogoods.py > nogoods.audit.json
```
`verified_nogoods.emit(engine, cardinality_37_guard)` emits only agreements of both independent solvers, under the explicit target-cardinality guard in the even orientation. Re-run in a separate directory if you need to preserve the logged baseline.
