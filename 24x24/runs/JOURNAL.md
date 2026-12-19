# 24×24 research journal

This is the handoff index for the 24×24 problem. Keep one dated directory per run under this folder. Put the verified result, failed or incomplete attempts, pinned inputs, reproduction commands and continuation checkpoint in that run's report. Append a short entry here pointing to it. The public [problem overview](../README.md) only needs updating when the overall status changes.

## 2026-12-19 · First Astra pass

- **Status:** `36 ≤ D_mono(24) ≤ 37`. No valid 37-point construction and no complete exclusion of 37.
- **Construction:** [Report](2026-12-19-astra-first-pass/construction/README.md) · [replay guide](2026-12-19-astra-first-pass/construction/REPRODUCE.md). Three additional, distinct 36-point arrangements; the best 37-point heuristic trial still had a collinear triple. The report lists the exact local exclusions, which should not be rerun as if they were open.
- **Upper bound:** [Report and replay](2026-12-19-astra-first-pass/upper/README.md). Independently checked: the normalized lone left-edge cell `(0,2)` cannot occur in a 37-point set, and neither can both corners of the selected colour. The corner-adjacent result is more limited: its data still contain 1,085 open frames.
- **Continue:** Try the 35 pending bottom-edge pairs for the lone left-edge cell `(0,20)`. From this journal's directory run `cd 2026-12-19-astra-first-pass/upper && python3 -B verify24.py 20 --json` and use the `pending` field. The other open family has two points on every edge and does not contain both selected-colour corners. On the constructive side, prioritize different asymmetric configurations rather than small variations of checked witnesses.
