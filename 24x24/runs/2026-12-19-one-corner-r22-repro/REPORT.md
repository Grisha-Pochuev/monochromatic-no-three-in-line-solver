# 24×24 one-corner all-two certificate reconstruction (through R22)

## Exact scope and status

One checkerboard colour; exactly one selected eligible corner, normalized to `(0,0)`; exactly two selected points on each edge. Every straight line is allowed in the collinearity test. This is a conditional exclusion computation, not a proof for the other corner or edge-count cases.

Of 35,904 canonical diagonal profiles for this subclass, 35,875 are excluded by the combined verified evidence. **29 profiles and 387 second-point anchors remain open.** The working record has 125 checked DRAT traces. There is still no whole-board conclusion beyond 36–37.

- [Exact frontier](FRONTIER.json) · [387 continuation anchors](remaining-387-anchors.keys) · [formula compatibility record](FORMULA-COMPATIBILITY.json) · [checksums](SHA256SUMS.txt).
- [Part 01](repro-inputs.zip.part01) · [Part 02](repro-inputs.zip.part02) · [Part 03](repro-inputs.zip.part03) · [Part 04](repro-inputs.zip.part04) · [Part 05](repro-inputs.zip.part05). Download the raw bytes of each part.

## Reconstruct the package

```sh
cat repro-inputs.zip.part01 repro-inputs.zip.part02 repro-inputs.zip.part03 repro-inputs.zip.part04 repro-inputs.zip.part05 > repro-inputs.zip
sha256sum -c SHA256SUMS.txt
unzip repro-inputs.zip -d repro-inputs
cd repro-inputs
sha256sum -c SHA256SUMS.txt
python3 -B rebuild_epoch_proofs.py --offset 0 --limit 125
```

The reconstructed package contains the actual pinned mathematical inputs, the independent profile enumerator, compressed exact integer certificates and all 125 formula specifications. All 125 DIMACS hashes were regenerated and matched. `rebuild_epoch_proofs.py` without a solver only checks formulas; that alone does not establish UNSAT.

**The original archived DRAT files are not included.** The package README explains how to generate fresh proofs with Kissat and verify them independently with the included DRAT-trim source. Those new proofs need not have the same trace bytes as the archived ones, but they must check against the same formula. A timeout is not an exclusion. The README also gives the exact aggregate replay and continuation commands.
