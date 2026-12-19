# Reproduce R08

The anchor and incremental geometry dependency are R07's published `away-37.txt` and `reverse_repair.cpp`; [validate_run.py](validate_run.py) verifies both pins. There are no external data dependencies beyond the repository.

```sh
R07=../2026-12-19-astra-team-r07-construction
g++ -O3 -std=c++17 packed_shell10.cpp -o replay
nice -n 19 ./replay --fixture > fixtures.log
nice -n 19 timeout -s TERM 110 ./replay "$R07/away-37.txt" 105 0 250 shell10.37.txt > shell10.log
python3 -B validate_run.py
```

The fixture compares the new packed, cached predicate against direct exhaustive deletion masks for a thousand small random finite graphs and all 6–11 applicable budgets. It requests both Boolean decisions and actual forced-cover solutions. It also checks the disjoint first-element partition against a literal small subset enumeration. This is a finite correctness control, not a purported proof over all inputs; the exact combinatorial argument appears in [REPORT.md](REPORT.md).

Shell bounds 0 through 250 cover the 251 possible first exterior points. A resumed run can skip verified prefix shards and set first_index to the first UNKNOWN/unentered slot. An open late shard is not equivalent to a negative result. Do not mix a partial shard log with the complete baseline audit script without retaining both independent scope files. Re-running d≤9 is not part of this recipe.

## Completion by a disjoint second method

If the packed process reaches a time limit, identify the first index not closed by its log. Every unresolved exterior set has **every** exterior cell at or after this index (because its least cell is at or after the index). The completion engine enforces the index floor in the exterior availability bitset from initialisation and at every update. It checks exactly d=10 only with deletion masks, not the earlier completed exterior-prefix cases or any lower shell.

```sh
# The sequence checks the finished first-process marker before doing any work.
bash run_forward.sh
python3 -B validate_run.py
```

The two algorithms cover disjoint parts of the d=10 shell. This is not a twofold proof of every d=10 branch. Completeness requires the packed algorithm to cover the full prefix and the second algorithm to finish all eligible deletion masks under its complementary floor. Partial data from either stage remain partial.
