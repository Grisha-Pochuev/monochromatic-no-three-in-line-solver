# Continuation: collect unique four-projection profiles and test the complete fibres

This follow-on pipeline does not restart the old radius searches or the same three closed profiles. A candidate is first sampled by a constructive search without fixing its prior coordinates. The scout saves up to 96 distinct profiles with 37 even cells and at most twelve forbidden triples overall, but none in the four given directions. Complete four-word signatures are canonicalized under all colour-preserving board symmetries; the exact checker skips signatures previously tested in this run and the three proven exclusions in [FIBRES.md](FIBRES.md). Each later search frees every cell while preserving the four words. The score only orders profiles, never proves infeasibility.

Pass the same reconstructed inputs as in [REPLAY.md](REPLAY.md). Run only after other computations in this lane have ended:

```sh
g++ -O3 -std=c++17 profile_scout.cpp -o replay/profile_scout
g++ -O3 -std=c++17 fibre.cpp -o replay/fibre
I=replay/inputs
nice -n 19 replay/profile_scout "$I/published36.txt" progression/scout 20261233 390 \
 "$I/flammen36.txt" "$I/flammen18-36.txt" "$I/multi-series.36.12.txt" "$I"/seeds/*.txt \
 new-36-witness.txt second-new-36-witness.txt progression/proj.near.txt progression/proj2.near.txt \
 progression/proj.profile.txt progression/proj2.profile.txt progression/oversize.compound-near-1.txt \
 progression/oversize.compound-near-2.txt > progression/scout.log
python3 -B scout_check.py --native replay/fibre --native-seconds 12 --pb-seconds 45 --limit 16 --pb-limit 12
```

The exact checker writes one entry per tested canonical profile in `progression/scout-fibres/ledger.jsonl`, with SHA of the actual coordinate file and native log, whether PB independently agreed, and a canonical edge tag when applicable. It resumes without repeating ledger entries. An exhausted **single profile** changes no whole-frame or diagonal-root count. If a valid 37 occurs, it is saved and independently tested by all 7,770 determinants before any claim. The scope of this cycle is selected profiles, not exhaustive coverage of every 37 configuration.

## Alternative generator when the first samples are repeats

The alternative generator explicitly bans all orientations of each already sampled **four-word tuple** from the sampling model. It retains actual separate line constraints and adds up to four further violated lines after each sampled model. Every archived model is audited, but this sampler's own eventual UNSAT after no-goods would only be a restricted sampling exhaustion. The follow-on checker is separately run on individual words without the sampling no-goods:

```sh
nice -n 19 python3 -B profile_sampler.py --seed 20261324 --seconds 360 --count 22
python3 -B scout_check.py --pool-prefix sampler --native replay/fibre   --native-seconds 10 --pb-seconds 38 --limit 14 --pb-limit 10
```

For the verification-only continuation (not additional profiles), run `python3 -B confirm_scout.py` after the primary checker. The independent rechecks are separate entries and must be merged by canonical ID, not counted as new cases. Use `python3 -B merge_verified_profiles.py` to recreate the checked terminal ledger.
