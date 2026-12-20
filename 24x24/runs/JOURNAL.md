# 24×24 research journal

This is the handoff index for the 24×24 problem. Keep one dated directory per run under this folder. Put the verified result, failed or incomplete attempts, pinned inputs, reproduction commands and continuation checkpoint in that run's report. Append a short entry here pointing to it. The public [problem overview](../README.md) only needs updating when the overall status changes.

## 2026-12-19 · First Astra pass

- **Status:** `36 ≤ D_mono(24) ≤ 37`. No valid 37-point construction and no complete exclusion of 37.
- **Construction:** [Report](2026-12-19-astra-first-pass/construction/README.md) · [replay guide](2026-12-19-astra-first-pass/construction/REPRODUCE.md). Three additional, distinct 36-point arrangements; the best 37-point heuristic trial still had a collinear triple. The report lists the exact local exclusions, which should not be rerun as if they were open.
- **Upper bound:** [Report and replay](2026-12-19-astra-first-pass/upper/README.md). Independently checked: the normalized lone left-edge cell `(0,2)` cannot occur in a 37-point set, and neither can both corners of the selected colour. The corner-adjacent result is more limited: its data still contain 1,085 open frames.
- **Continue:** Try the 35 pending bottom-edge pairs for the lone left-edge cell `(0,20)`. From this journal's directory run `cd 2026-12-19-astra-first-pass/upper && python3 -B verify24.py 20 --json` and use the `pending` field. The other open family has two points on every edge and does not contain both selected-colour corners. On the constructive side, prioritize different asymmetric configurations rather than small variations of checked witnesses.

## 2026-12-19 · Team R02, construction round complete

- [Construction report](2026-12-19-astra-team-r02-construction/REPORT.md) · [replay](2026-12-19-astra-team-r02-construction/REPLAY.md) · [verified profile ledger](2026-12-19-astra-team-r02-construction/VERIFIED-PROFILES.json).
- Three additional 36-point monochromatic witnesses passed all collinearity checks. No valid 37-point witness was found. Multiple exact checks independently ruled out 19 distinct complete four-family occupancy profiles, not 19 diagonal-only classes or the entire board. The profile ledger is usable by the zero-corner search without duplicating those exact cases.
- The next construction round starts from the surviving diagonal profiles maintained by the three exclusion branches. Do not rerun these 19 fixed profiles or treat the 37-point four-direction relaxation as a valid complete arrangement. Current board bounds remain 36–37.

## 2026-12-19 · Astra Team R03 · construction

- [Report](2026-12-19-astra-team-r03-construction/REPORT.md) · [replay and next steps](2026-12-19-astra-team-r03-construction/REPLAY.md) · [exact ledger](2026-12-19-astra-team-r03-construction/final-exact/ledger.jsonl).
- One new complete X/Y/S/D profile (frame 4578467) was excluded by exhausted native enumeration and a separate full-geometry PB check. Both were independently rerun from a clean copy. No R02 profile was counted again, and an entire S/D class was not excluded.
- The timed global, restricted lazy, rectangle and flow searches did not yield a 37-point witness. The exact board maximum remains 36–37. The next round works on modular fragments rather than repeating these searches.

## 2026-12-19 · Astra Team R04 · modular construction

- [Report](2026-12-19-astra-team-r04-construction/REPORT.md) · [replay and next steps](2026-12-19-astra-team-r04-construction/REPLAY.md) · [verified restrictions](2026-12-19-astra-team-r04-construction/nogoods.audit.json).
- Native enumeration and all-line PB agreed on 133 conditional two-class exclusions. The other 98 native-only exclusions are not fed to the next search; 40 of the 271 tested scopes remained unresolved. None of these counts represent entire diagonal classes.
- The checked exclusions give 510 symmetry-expanded restrictions guarded by the 37-point target. No valid 37 was found; the exact board maximum remains 36–37. Use these restrictions in the next broader search without repeating the modular run.

## 2026-12-19 · Astra Team R05 · guarded construction

- [Report](2026-12-19-astra-team-r05-construction/REPORT.md) · [replay and pinned inputs](2026-12-19-astra-team-r05-construction/REPLAY.md) · [fixed-profile audit](2026-12-19-astra-team-r05-construction/post-probe/ledger.json).
- The combined global and lazy searches reached their time limits without a 37-point witness. They do not prove an upper bound.
- One new complete X/Y/S/D profile (frame 3266699) was excluded; independent clean repeats of native exhaustion and full-geometry PB confirmed it. The result does not exclude its whole S/D class or its boundary frame. The maximum remains 36–37. Next: search genuinely new neighborhoods of the verified 36-point configurations.

## 2026-12-19 · Astra Team R06 · new witness neighborhoods

- [Report](2026-12-19-astra-team-r06-construction/REPORT.md) · [replay](2026-12-19-astra-team-r06-construction/REPLAY.md) · [verified overlap limits](2026-12-19-astra-team-r06-construction/overlap-caps.json).
- Three new neighborhoods around validated 36-point witnesses were checked. Agreement between distinct exact enumerations supports overlap limits 27, 26, and 27 for any 37-point solution. The stronger native-only limits for two inputs were not fed back as independently confirmed restrictions.
- The row/column rank experiment found no 37; its best trial still has two forbidden triples. Maximum remains 36–37. Retain the confirmed local limits and do not rerun identical windows.

## 2026-12-19 · Astra Team R07 · repair neighborhood

- [Report](2026-12-19-astra-team-r07-construction/REPORT.md) · [replay](2026-12-19-astra-team-r07-construction/REPLAY.md) · [verified scope](2026-12-19-astra-team-r07-construction/replay.audit.json).
- The 37-cell diagnostic anchor has two disjoint forbidden triples. Two independent exact enumerations ruled out repairs through nine replacements, hence any valid 37 shares at most 27 cells with this anchor or its geometric images.
- This is a new neighborhood, not part of the previously closed overlap windows. If continuing locally, the first unchecked shell is ten replacements. The global maximum remains 36–37.

## 2026-12-19 · Astra singleton exclusion · normalized y=20

- [Exact claim and replay archive](2026-12-19-astra-team-r02-single-edge/README.md) · [cover manifest](2026-12-19-astra-team-r02-single-edge/COVER.json) · [trace plan](2026-12-19-astra-team-r02-single-edge/TRACE-PLAN.json).
- No 37-point even-colour board has exactly (0,20) on the left and two points on each of the other three edges. Exact geometry eliminated 6,392 of 6,596 profiles; all remaining 204 have disjoint checked proof cases. The final profile 45 was independently replayed.
- This is only the normalized y=20 class and its isometries. The other singleton positions and the all-two cases still need proof. Maximum remains 36–37.

## 2026-12-19 · Astra singleton R03 · normalized y=4

- [Replay and proof archive](2026-12-19-astra-team-r03-singleton-y4/README.md) · [report](2026-12-19-astra-team-r03-singleton-y4/REPORT.md) · [exact frontier](2026-12-19-astra-team-r03-singleton-y4/FRONTIER.json).
- The checked integer cuts and gated DRAT proofs ruled out eight profiles (19, 41, 53, 161, 230, 233, 265, 356). Exactly 62 of the previously open 70 y=4 profiles remain.
- A further round will use the frozen remainder with conditional moment bounds, not repeat the narrow pilot. This does not alter the full-board interval 36–37.

## 2026-12-19 · Astra Team R08 · tenth repair shell

- [Report](2026-12-19-astra-team-r08-construction/REPORT.md) · [replay](2026-12-19-astra-team-r08-construction/REPLAY.md) · [scope and checked results](2026-12-19-astra-team-r08-construction/replay.audit.json).
- Extending R07 without redoing the lower shells, a packed exterior-first exact solver covered all 251 disjoint first-cell cases of the tenth shell (238 exhausted and 13 ruled out at entry). It found no 37. The independent small fixtures check the packing and cover routine, not the full shell with a second algorithm.
- Combined with R07, the new local limit is 26 cells in common with the diagnostic anchor or an isometric image. The next local shell is eleven replacements; the full board remains 36–37.

## 2026-12-19 · Astra singleton R04 · moment split for y=4

- [Replay archive](2026-12-19-astra-team-r04-singleton-y4-moments/README.md) · [report](2026-12-19-astra-team-r04-singleton-y4-moments/REPORT.md) · [exact frontier](2026-12-19-astra-team-r04-singleton-y4-moments/FRONTIER.json).
- Profile #187 has 24 exact moment cases. Two were ruled out by integer certificates and six by independently verified DRAT. Sixteen remain and the whole profile is still open. Timeout attempts were not counted.
- The successor can resume from two specified open moment cases with exact mod-3 conditioning. There are still 62 open profiles at y=4 and the board bound remains 36–37.

## 2026-12-19 · Astra singleton R05 · residue-tag split for y=4

- [Replay archive](2026-12-19-astra-team-r05-singleton-y4-tags/README.md) · [report](2026-12-19-astra-team-r05-singleton-y4-tags/REPORT.md) · [exact frontier](2026-12-19-astra-team-r05-singleton-y4-tags/FRONTIER.json).
- Exact residue tags and verified DRAT close (6,2106) and (6,2142) in profile #187. Three tags were excluded by integer certificates and four by the checked proofs. The total is 10/24; the earlier timed-out combined formula still serves only as a diagnostic.
- Continue from the 14 open moment nodes without touching R03–R05. The 62 open profiles at y=4 and the full-board interval 36–37 have not changed.

## 2026-12-19 · Astra singleton R06 · weighted bounds for y=4

- [Replay archive](2026-12-19-astra-team-r06-singleton-y4-weighted/README.md) · [report](2026-12-19-astra-team-r06-singleton-y4-weighted/REPORT.md) · [frontier](2026-12-19-astra-team-r06-singleton-y4-weighted/FRONTIER.json).
- Weighted integer envelopes and independently checked gated DRAT exclude (4,2116) and (4,2128) in profile #187. The cover is 12/24; the profile is not closed. The 62-profile y=4 frontier and whole-board interval 36–37 are unchanged.
- Follow the pinned residual ranking for the 12 remaining nodes; keep timed-out branches open and do not modify R03–R06.

## 2026-12-20 · checkerboard 24x24 repair R09 partial d11

- [Report](2026-12-19-astra-team-r09-construction/REPORT.md) · [replay](2026-12-19-astra-team-r09-construction/REPLAY.md) · [next cases](2026-12-19-astra-team-r09-construction/NEXT.md).
- The eleventh repair shell has 15 of 251 exact first-exterior cases verified: four replayed after recovery and eleven newly exhausted. Cases 1, 6 and 19 ended UNKNOWN; cases 2, 3 and 20–250 were not entered. The full eleven-replacement shell is not excluded, and the global maximum remains 36–37.

## 2026-12-20 · independent checkerboard 24x24 no-corner profile proof

- [Proof and replay](2026-12-20-astra-no-corner-r09-independent/REPORT.md) · [exact ledger](2026-12-20-astra-no-corner-r09-independent/independent-ledger.json).
- One explicitly named diagonal pair in the no-corner all-two case was independently excluded by exact geometric residue branches and 30 verified integer dual leaves. The candidate list selected the pair, but no external blacklist or historic exclusion is used in its proof. This does not establish a total residual count or alter the 36–37 bound.

## 2026-12-20 · R10 · independent no-corner proof

- [Report and replay](2026-12-20-astra-no-corner-r10-independent/REPORT.md) · [exact five profiles](2026-12-20-astra-no-corner-r10-independent/ROOTS.json).
- Five more complete diagonal pairs in the no-corner all-two case are independently excluded, with exact residue splits and integer dual witnesses. The candidate list is not a premise of the proofs. This is distinct from the previous single-profile certificate and not a global residual count.
- Whole-board maximum remains 36–37. Retain the explicitly proved profile list; the legacy frontier without its proof bytes is not a certified exclusion.

## 2026-12-20 · singleton y=4 R07 recovery

- [Replay archives](2026-12-19-astra-team-r07-recovery-singleton-y4/README.md) · [report](2026-12-19-astra-team-r07-recovery-singleton-y4/REPORT.md) · [continuation frontier](2026-12-19-astra-team-r07-recovery-singleton-y4/FRONTIER.json).
- Seven lost moment certificates for profile #187 were reconstructed and independently checked. Eleven exact integer tag cuts and 15 checked DRAT traces exclude all tags of those seven nodes; 19 of 24 moment nodes are now independently supported by durable files.
- The five remaining moment nodes are listed in the continuation frontier. The y=4 frontier is still 62 full diagonal profiles, and the whole board remains bounded by 36 and 37.

## 2026-12-20 · singleton y=4 R08 axis occupancy

- [Replay archive](2026-12-19-astra-team-r08-singleton-y4-axis/README.md) · [report](2026-12-19-astra-team-r08-singleton-y4-axis/REPORT.md) · [continuation frontier](2026-12-19-astra-team-r08-singleton-y4-axis/FRONTIER.json).
- Exact axis occupancy recovered the full three-tag cover for (6,2138) in profile #187: one strict integer cut and two independently checked DRAT traces. The separate cold replay from the archive passed. The profile now has 20 of 24 moment cases excluded.
- Four moment cases in this profile remain open. The y=4 frontier is still 62 diagonal profiles, and the full-board maximum remains 36 or 37.

## 2026-12-20 · one-corner all-two R22 reconstruction kit

- [Scope and reconstruction](2026-12-19-one-corner-r22-repro/REPORT.md) · [exact frontier](2026-12-19-one-corner-r22-repro/FRONTIER.json) · [387 open anchors](2026-12-19-one-corner-r22-repro/remaining-387-anchors.keys).
- For this subclass only, 35,875 of 35,904 canonical diagonal profiles are excluded; 29 profiles and 387 anchors remain. The kit includes the exact integer certificates and recipes for all 125 recorded checked DRAT cases, not the archived DRAT files. All 125 DIMACS hashes were regenerated and matched; a fresh proof still requires independent verification. The whole-board maximum remains 36–37.

## 2026-12-20 · R10 · construction, second-index split

- [Scope and proof](2026-12-19-astra-team-r10-construction/REPORT.md) · [replay](2026-12-19-astra-team-r10-construction/REPLAY.md) · [exact ledger](2026-12-19-astra-team-r10-construction/verified.audit.json).
- Closed first exterior index 19 only, at exactly eleven replacements about the pinned away anchor. All 231 second slots closed: 220 exhaustive searches, one exact pair exclusion, ten tail capacity exclusions. No timeout or valid 37 in this scope.
- Combined with R09, 16 of 251 first-index shards are exact exclusions for this anchor and distance. The whole-board maximum remains 36 or 37.

## 2026-12-20 · R11 · no-corner joint residue census

- [Report and replay](2026-12-19-astra-team-r11-no-corner-joint-census/REPORT.md) · [72 attempted pairs](2026-12-19-astra-team-r11-no-corner-joint-census/ATTEMPTED.keys) · [manifest](2026-12-19-astra-team-r11-no-corner-joint-census/SHA256SUMS).
- Tested a joint modulo-3 census and selector-conditioned physical quotas on 72 canonical S/D pairs outside the 325 previously attempted pairs. The cold check reproduced the 120 positive controls and the empty exclusion ledger.
- No complete S/D pair was excluded. All 72 tested pairs remain open; no historic frontier is certified by this run. Continue on other pairs or with a different filter, not with repeated timeouts. The whole-board maximum remains 36 or 37.

## 2026-12-20 · singleton y=4 R09 completes diagonal profile #187

- [Replay archive](2026-12-19-astra-team-r09-singleton-y4-axis-remaining/README.md) · [report](2026-12-19-astra-team-r09-singleton-y4-axis-remaining/REPORT.md) · [moment frontier](2026-12-19-astra-team-r09-singleton-y4-axis-remaining/FRONTIER.json) · [remaining y=4 profiles](2026-12-19-astra-team-r09-singleton-y4-axis-remaining/PROFILE_FRONTIER.json).
- Closed the last four exact moment nodes of profile #187. Cold replay verified all 21 supplied DRAT traces and the complete 15-tag cover for those four nodes; #187 is now excluded in its entirety (24/24).
- This excludes one y=4 profile, not the whole y=4 singleton case. Exactly 61 other y=4 profiles in this ledger remain open, and the whole-board maximum is still either 36 or 37.

## 2026-12-20 · R23 · one-corner all-two forced-switch audit

- [Report and fresh replay](2026-12-20-one-corner-r23-flowarc/REPORT.md) · [three exact formula specifications](2026-12-20-one-corner-r23-flowarc/PROOF-PLAN.jsonl) · [frontier](2026-12-20-one-corner-r23-flowarc/FRONTIER.json) · [384 remaining anchors](2026-12-20-one-corner-r23-flowarc/remaining-384-anchors.keys).
- For this subclass only, the three remaining anchors @18, @19 and @20 of the named target profile were excluded by independently checked new DRAT on the strengthened formulas. The exact residual is now 28 profiles / 384 anchors; no conclusion beyond 36–37 follows for the whole board.
- The independent switch-cost audit and generator are public. The archived DRAT payloads are not included; use the documented fresh generation and independent check if reproducing those exclusions.

## 2026-12-20 · singleton y=4 R10 completes diagonal profile #274

- [Replay archive](2026-12-19-astra-team-r10-singleton-y4-min-cover/README.md) · [report](2026-12-19-astra-team-r10-singleton-y4-min-cover/REPORT.md) · [complete ranking](2026-12-19-astra-team-r10-singleton-y4-min-cover/RANKING.json) · [continuation frontier](2026-12-19-astra-team-r10-singleton-y4-min-cover/FRONTIER.json).
- Ranked all 61 prior profiles by their predicted exact moment/tag cover. #274 and #201 tied at 50 admissible pairs; #274 had 16 rather than 17 moments. Only #274 was examined for exclusion.
- The complete 16-moment cover of #274 is now excluded: seven exact integer moment cuts, 32 further exact integer tag cuts and two independently checked DRAT traces. Cold proof and ranking replays passed. The other 60 y=4 profiles remain open; the whole-board maximum is unchanged at 36 or 37.

- 2026-12-20: [Fixed-orientation triple unions](2026-12-20-fixed-triple-unions/REPORT.md). Four scoped exclusions, exact cover replay; overall bound still 36–37.

- 2026-12-20: [Fixed four-witness pool hitting list and one-point extensions](2026-12-20-four-witness-hitting-list/REPORT.md). Exact scoped exclusions; 36–37 unchanged.
