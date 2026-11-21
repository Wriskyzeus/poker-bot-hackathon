# TASK-CLAUDE-005 Report — Open-source solver / preflop-table opportunity for UO-Monte

Author: Claude (research workspace /tmp/t005). No edits to bot.py, pokercore/, Codex's branch; nothing committed/pushed; sealed seeds 1001–1200 untouched. Compared against committed V3.4 (a5ea561f…) using TASK-004 logs (dev/hold seeds only).

## 1. Verdict
- **Preflop solver-chart swap: NO-GO as a "substantial" improvement.** Measured V3.4 deviation from Nash push/fold costs only ~0.005–0.047 bb per short-stack SB spot (see §4). Marginal.
- **Optional micro-GO (low priority, only if Codex has spare time after V3.7):** a ≤6 bb effective-stack SB jam/fold override using our OWN generated table (§3). Legally clean. Expected gain ≈ 0.02 bb/hand on ≤5 bb hands only.
- **Range-conditioned flop/turn/river equity + action EV: the larger opportunity** (TASK-004 bleed: ~141.7k + 100.1k chips on float-and-fold calls, −46,164 vs trapper). Recommend Codex TASK-007 target this, not chart swaps. (I could not validate the postflop model here; that is a prediction, not a measurement.)
- **No third-party code or data is proposed for incorporation.**

## 2. License / provenance table (verified at pinned SHAs, local clones)
| Repo | URL | SHA | License evidence | Decision |
|---|---|---|---|---|
| noambrown/poker_solver | https://github.com/noambrown/poker_solver | 6a10442877ffc8fd28af93e16e279b9bbdd97b2a | LICENSE: MIT, © 2025 Noam Brown | Research reference only; nothing copied |
| cRITlamb/poker_solver | https://github.com/cRITlamb/poker_solver | f78f1b2bc338dd8cbb5226ecb8398bbdb3635676 | LICENSE MIT © 2026 ashen; pyproject MIT. Ships `charts/pushfold_v1.json` (ante 0, 2–15 bb, jam/fold only) | Used only as an independent cross-check of my numbers; NOT copied. Data-rights of its chart outputs: MIT covers repo files; no separate data statement → treat as unknown if ever copied |
| chirenonhive/poker-solver | https://github.com/chirenonhive/poker-solver | 6d54d3725c50d5e74c8971723a616eb52d664f3c | MIT © 2026 poker-solver contributors | CLI cross-check attempted, timed out (120 s) → **not completed** |
| matteo-psnt/poker-solver | https://github.com/matteo-psnt/poker-solver | 3e1bcd10ca9113f0350a3a2aa49ebd0cdacf6ce4 | MIT © 2026 Matteo Pesenti | Reference only |
| bupticybee/TexasSolver | https://github.com/bupticybee/TexasSolver | 00f4f16d1c11af53d3b32d04f27432616d50cdde | **AGPL-3.0** | EXCLUDED |
| jensbaagaard/poker-practice | https://github.com/jensbaagaard/poker-practice | 449993f78d995c77b72d0bcac418a8507dd6f783 | **No license file found** | EXCLUDED (unlicensed = all rights reserved) |

Required notices if anything MIT were ever copied: its copyright line + MIT permission text. **Currently none required**, because the proposed table comes from my own code (standard published algorithms: regret matching, best response) plus eval7 equity (already an allowed runtime dependency; used offline only). Residual unknowns: (a) published starter-kit rules don't expressly address third-party code, and the verbal organizer permission is secondhand → flag for direct organizer confirmation before any MIT code/data is included; (b) the tables are numbers computed by us, so no third-party data rights are involved.

## 3. Generated artifacts (own solver, fully permitted)
- `equity_matrix.py` → 169×169 class-vs-class equity (eval7 MC, 100k iters/pair, suit-symmetry). Sanity: total combo weight 1,624,350 exact; symmetry error max 0.0083 (mean ~0.0016); AA v KK 0.818, 72o v AA 0.118.
- `pushfold_solver.py`: regret matching w/ linear averaging, SB jam/fold vs BB call/fold, antes as dead money, effective stack before antes (so showdown = S(2E−1)).
- `nash_tables.json`: jam/call frequency for 169 classes at 3,4,5,6,7,8,10,12,15 bb × ante 0 and 0.1 bb (engine's ante ≈ bb/10). sha256 prefix ab3f8721604e06d6; equity.npy d36ebb867fa3d891; weights.npy 1c1ae4164bf87d41.
- **Validation:** exploitability ≤0.0095 mbb/hand at all 18 cells (≤0.0001 at 10 bb ante 0 with 30k iters). Cross-check vs cRITlamb pushfold_v1 (ante 0): SB jam% 71.4/72.5 (5 bb), 58.3/58.4 (10), 45.7/46.6 (15); BB call% 62.2/61.8, 37.4/37.6, 28.5/28.4. Only 2–3 of 169 classes differ by >0.5 at each depth (near-indifferent hands, e.g. 96o, 84s, T7o). Mixed-strategy hands are rounded in my cross-check.
| eff. stack | SB jam % (ante .1) | BB call % (ante .1) |
|---|---|---|
| 3 | 83.1 | 98.2 |
| 5 | 73.8 | 67.2 |
| 8 | 67.2 | 48.0 |
| 10 | 61.7 | 40.5 |
| 12 | 56.9 | 35.6 |
| 15 | 50.1 | 29.8 |

## 4. Measured: V3.4 vs Nash (TASK-004 dev+hold logs, 12 runs)
Share of hands with effective stack ≤15 bb: standard ≈ 20%, turbo ≈ 30%, flat 10 bb = 100% (flat10 is an artificial stress test). The real tournament schedule is unknown.
V3.4 first action as SB (non-≥15 bb buckets): fold 34%, jam ~11%, non-all-in raise ~55%. Of pure jam/fold decisions, EV-loss vs Nash best-pure response (against Nash BB):
| eff. stack | spots | V3.4≠Nash | avg loss bb/spot |
|---|---|---|---|
| ≤5 | 578 | 201 | 0.047 |
| 5–8 | 744 | 114 | 0.014 |
| 8–12 | 625 | 65 | 0.010 |
| 12–15 | 247 | 13 | 0.005 |
Disagreements are overwhelmingly V3.4 **folding** marginal hands Nash jams (96o, T3o, 86o, 65o at ≤5 bb; 76o, 74s, 64s at 8–12 bb). Explainable: V3.4 is slightly too tight in the SB at very short stacks.
Realized results vs the two caricature opponents at ≤8 bb: raise +0.75 bb avg (n=1617), jam +0.86 (n=319), fold −0.59 (n=1003). Only 18 raises were later folded to a re-raise (−41 bb total) → the "raise then fold" leak is small.
**Caveats:** (1) the ~55% non-all-in raises are NOT scored (push/fold model has no raise action); (2) opponents are not Nash, so BB-vs-jam comparisons are not meaningful (V3.4 folded 218 times where Nash calls, but the opponents' jam ranges are tight — do not read this as a leak); (3) no solver for limp/min-raise/3-bet lines at 10–15 bb was validated, so a chart is only trustworthy as a jam/fold override at ≤~8 bb.

## 5. Integration interface (if Codex chooses the micro-GO)
Import-time constant `PF_NASH = {depth: (jam_freq[169], call_freq[169])}` loaded from a ≤50 KB table; at decision time map hole cards→class index, depth = nearest of {3..15}, use only when effective stack ≤ ~6 bb (preflop, SB first to act and BB facing all-in), threshold 0.5 (or random with fixed-seed mixing). No solver, network, or file writes in `decide()`; table read at import only. Effort ≈ 1 h; risk low; unit test: 169-class lookup, exactness vs this JSON.

## 6. Chart swap vs range-conditioned postflop equity
Chart: bounded, ~0.02 bb/hand on ≤5 bb hands, zero legal risk. Postflop range-conditioning: addresses measured chip bleed that is ~2 orders of magnitude larger in TASK-004, but needs design (opponent range model from betting actions, stack-depth EV) and careful testing; bigger risk of overfitting to the toy opponents. **Recommended for Codex TASK-007**, with the table micro-GO optional.

## 7. Rules checklist
No new runtime dependencies (eval7 already allowed; used offline only); no network; no subprocess in bot; no external solver at runtime; no finalist bot code; no hidden-card access (analysis uses logs of my own matches); AGPL/unlicensed sources excluded; sealed seeds untouched; nothing committed. Shipping note: audit must not block shipping the best validated bot to `main` before 6:30 PM ET (5:30 PM checkpoint); `main` still held the starter bot when last checked.

## 8. Unknowns / not done
chirenonhive CLI cross-check timed out; antes not modeled by either MIT source so my ante rows are validated only by exploitability (and ante-0 agreement), not externally; 3–15 bb non-jam lines unsolved; actual tournament blind schedule unknown; organizer verbal permission unverified.

`git status --short` in my sandbox repo: `?? benchmarks/  ?? tests/test_benchmark_opponents.py  ?? tests/test_paired_eval.py` (TASK-003 files not committed from this sandbox). No tracked changes anywhere.
