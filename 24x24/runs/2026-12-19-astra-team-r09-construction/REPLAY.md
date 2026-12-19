# Reproduce R09 records

Use a fresh repository copy containing the sibling R07 path. Unpack this run in its directory. The clean checks need Python 3 and a GNU-compatible C++17 compiler.

```sh
sha256sum -c SHA256SUMS
python3 -B audit.py | cmp - production.audit.json
nice -n 19 g++ -O3 -std=c++17 shell11_kernel.cpp -o .shell11_kernel
nice -n 19 ./.shell11_kernel --fixture | cmp - fixtures-kernel.log
nice -n 19 ./.shell11_kernel --board-fixture ../2026-12-19-astra-team-r07-construction/away-37.txt | cmp - board-fixture.log
```

The audited data include the exact window caps actually used in windows.tsv. On a clean copy without the old output files, each row `LABEL SECONDS FIRST LAST MODE` is the exact invocation `bash run-range.sh LABEL SECONDS FIRST LAST MODE`. Use one process at a time; the lock enforces this within a working directory. Dynamic deadlines and per-branch wall time may differ across machines. The audit is a scope and recorded-log check plus direct geometric fixtures, not a second implementation of exhaustive board search.

Use NEXT.md to continue without duplicating proved shards; the original production.sh is archived for historical reconstruction, not a restart instruction. See RECOVERY.md for the source recovery and the sound graph-pruning argument.
