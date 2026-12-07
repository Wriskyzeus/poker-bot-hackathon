# TASK-CLAUDE-006 — Adversarial opponent suite and exploitability stress test of committed V3.4

Author: Claude (independent QA, branch `alwaleed/exploit-and-testing`, local only). Subject: committed V3.4 `a5ea561f…` (disposable copy, `bot.py` sha256 `e887f6a3…`). Nothing was committed, pushed or merged. `my_bots/uo_monte/`, `pokercore/`, Codex's V4 worktree and sealed seeds 1001–1200 were not touched or read.

## 1. Bottom line
V3.4 is **not robust against neutral-strength bluff-capable or positionally aggressive opponents under standard rising blinds**, even though these opponents are simple, original, and non-adaptive.

| Standard blinds, V3.4 pairs (W/D/L), all 5 opponents | Matches won by V3.4 |
|---|---|
| Dev seeds 601–620: **6 / 62 / 32** | 74 / 200 |
| Fresh holdout 621–640: **13 / 61 / 26** | 87 / 200 |

Both blocks point the same way. (The five opponents share code, so they are not 5 independent samples; do not multiply the evidence. The 10 BB flat-ante stress is the opposite: V3.4 18/63/19 dev and 20/70/10 holdout, i.e. fine.) Three weaknesses explain most of the loss (§4). None of this predicts finalist results: these are designed stress tests.

## 2. What was built (all original, standard library only)
`benchmarks/opponents/_adversary_src.py` is the single source; `build_adversaries.py` renders five self-contained bot folders (a test verifies each folder equals the rendering).

| Bot | Design |
|---|---|
| `bluffer_low / mid / high` | Value bets by strength; semi-bluffs draws; c-bets and barrels air along **nested** lines (a river bluff also bluffed earlier streets); sizes 0.33/0.4/0.55/0.66/0.8/1.3× pot (overbet-polarised river); OOP check-raise traps and draw check-raises; opens/3-bets/4-bets preflop; bluff multipliers 0.5×/1.0×/1.6×. |
| `pressure` | Positional preflop pressure: 2.2 bb opens at ~80% of hands, 3-bets (value + ~22% light band), 4-bets (value + bluffs), 5-bet jams; **push/fold mode at ≤15 bb** (ante-aware jam 46–78%, call 30–80% schedules); deliberately plain postflop. |
| `adaptive` | `bluffer_mid` plan + match-local tracker of public behaviour: fold-to-bet by street, fold-to-open, fold-to-3-bet; decayed counts (0.985/hand), dedup by (hand, log index), and a **fold inference** from stack arithmetic because a fold ends the hand and is never visible in the log. Memory is per-process (= per match). |

**Calibration disclosure (important).** The first version (v1) bluffed only ~5% of its river bets (spec: 25–35%), which would have made V3.4's heavy river folding look correct. I measured this, fixed the bluff gate (v2), and re-ran everything. v1 aggregates are kept in `results_v1_uncalibrated_aggregate/`; the v2 files are the deliverable. Even after the fix, measured **river bets were air-bluffs only 4% (low), 10% (mid), 13% (high)** (dev standard sample; the rest value or thin one-pair bets). The bluffers are therefore still value-heavy on the river; the river-bluff-catching question is addressed with a counterfactual analysis (§4.3), not with the win rate. The v1 holdout outcomes were visible to me before the recalibration, so treat **621–640 as lightly contaminated**; use fresh 641–660 for any future acceptance test.

**Intentional simplifications / leaks (disclosed):** coarse 5-level made-hand classes, lookup-table equities, no board-texture reasoning beyond draws, fixed bet menus, `pressure` never bluffs postflop and folds without a pair, `adaptive` models only fold rates. Hash-based "chance" (CRC32 of hand id + own cards + board + salt), so same state ⇒ same action.

## 3. Validation
* Official validator: `make validate BOT=benchmarks/opponents/<bot>` passes for all 5 (`validation/validate_*.txt`).
* `tests/test_adversary_opponents.py` (20 tests): stdlib-only imports (AST), no `eval/exec/open/subprocess/socket/threads/print`, no `hole_cards` key access; **legal actions on 2,500 real engine states** (raw functions, so the `try/except` fallback cannot hide bugs): check never when owing, raise amounts ≥ `min_raise_to` and < stack else all-in/call; short stacks/all-in boundaries; ante/blind semantics via real states; determinism; output unchanged if the opponent's `hole_cards` field is altered; adaptive tracker dedup, fold inference from stack, no-fold when stack shows showdown, direction of adaptation, per-process reset; latency <50 ms/decision. Whole repo suite: **111 tests OK** (`validation/unittest_all.txt`).
* Runner: 30 blocks × 40 matches = **1,200 matches, 600 duplicate pairs, 0 errors, 0 timeouts, 0 restarts, 0 incomplete**. V3.4 max think 56.5 ms; opponents max 8.2 ms. Python 3.10.20 venv, the official `play.py`; engine/core hash `2687febda342c653` in every match row.

## 4. Benchmark design
Seeds **601–620 (development)** and **621–640 (fresh holdout)**, each seed twice (V3.4 seat 0, then seat 1) → 40 matches per opponent per block per structure. Structures: standard rising blinds (primary), turbo and flat `100/200/20` at 2,000 stack (10 BB + ante) as stress cases (all runner-supported flags). Full per-block manifests (seed list, orientations, command lines) are in `results/*/manifest.json` and `matches.csv`; `analysis/aggregate.csv` has W/D/L and match wins per cell. Pair score W+0.5D is a team convention.

Combined dev+holdout pairs W/D/L for V3.4 (80 matches each):

| Opponent | Standard | Turbo | Flat 10 BB+ante |
|---|---|---|---|
| bluffer_low | 4/26/10 | 5/24/11 | 7/28/5 |
| bluffer_mid | 5/25/10 | 5/23/12 | 6/28/6 |
| bluffer_high | 2/26/12 | 7/25/8 | 6/29/5 |
| pressure | **4/21/15** | 8/18/14 | 8/26/6 |
| adaptive | 4/25/11 | 4/25/11 | 11/22/7 |

`pressure` is the cleanest signal: standard dev 2/10/8, holdout 2/11/7. `adaptive` is no stronger than `bluffer_mid` (33 vs 35 match wins), so **I found no evidence that V3.4 is being exploited by adaptation specifically**; its tracker is shallow. The static weaknesses below already suffice.

## 5. Three most serious exploitable weaknesses (standard blinds, dev+holdout logs)
Caution applied throughout: chips lost after a call are not proof the call was wrong. Evidence is given as frequencies plus an *exact* river counterfactual. Hindsight (opponent hole cards) is used only offline for labelling; bots never see it.

### #1 Unconditional flop calling creates a "float-and-fold" chain (all opponents)
* V3.4 **calls about 90% of medium and 97% of small flop bets**, including **93–95% of bets made with pure air** (vs bluffer_mid: air 94.8%, pair 98.1%, two pair+ 86.3% — almost no range sensitivity). It then folds ~22–27% of medium turn bets and **70–74% of river bets**.
* 54–57% of hands with a flop call end with V3.4 folding later vs the bluffers (39% vs pressure). Those hands average **−3.4 to −5.2 bb per hand** (≈ −2,000 bb per opponent over 80 matches: `analysis/extra.txt`, `decomposition.txt`). The river folds themselves are mostly *correct* (hindsight win rate when folding 22.3% vs 29.1% price), which locates the error upstream: paying flop/turn prices with hands that do not intend to continue.
* Trace A (seed 609, hand 71, vs bluffer_high): V3.4 holds Q♠6♦ on 5♠A♠J♦, check-calls 500 on the flop with Q-high, calls 1,320 on the turn, folds to a 3,712 river bet; the opponent held 8-high and V3.4's Q-high would have won (net −2,320). One example; the statistics above are the evidence.
* **Defense:** price- and range-conditioned flop/turn continue thresholds (fold no-pair/no-draw hands that lack a plan to showdown vs bets; call with real equity; occasional raises), and decide the *line* (flop→river) before calling. **Tests:** (a) spot tests: Q-high, no draw, A-J-5 board facing 0.5-pot flop bet must fold ≥ X%; (b) behavioural metric: share of flop-calls that later fold ≤ 35% (now 54–57%) vs all bluffers; (c) V4 must not lose pair score vs `bluffer_*`.

### #2 Preflop over-folding against positional steals and 3-bets
* In the BB, V3.4 **folds 56% of 2.2 bb opens from `pressure`** (defends 44%, incl. 3-bets). Pot-odds minimum defence for a 2.2 bb open is about 73% (a theoretical upper bound; practical OOP defence is lower). As SB after opening, it **folds 62% to 3-bets** (defends 38%; pot-odds MDF vs 3x about 67%). SB net +0.20 bb/hand vs pressure but BB −0.89; pressure pair result 4/21/15.
* **Defense:** widen BB defence and add price-based 3-bet/call/4-bet continues vs small opens; defend 3-bets by price. **Tests:** unit table of (hand class × open size 2.0–3.0×) with minimum defend-frequency assertions; paired benchmark vs `pressure` on **fresh** seeds (641–660): target pair score ≥ 0.5 (now 0.36). Check that wider defence does not hurt vs `bluffer_*`.

### #3 Static river policy ignores the opponent's bluff frequency
* V3.4 folds **~74% of medium (≤0.8 pot) and 82–88% of overbet river bets regardless of who is betting**; fold rate vs hands that were air (77–86%) is *higher* than vs strong hands (60–71%): decisions follow V3.4's own hand, not the opponent's range.
* Exact river counterfactual (calling would win vs the opponent's real hand): vs bluffer_low/mid folding is right or ~neutral (win 24–29% vs 29–30% needed), but vs **bluffer_high** folds to medium bets would have won 32.4% vs 29.8% needed (+1.75 bb/spot) and to **overbets 45.6% vs 36.1% needed (+6.95 bb/spot, n=79)**. Against `pressure` folding is right (6% vs 27%). So the leak is *non-adaptivity*: a bot that bluffs more or overbets wins it. Small samples (n=36–79 per overbet cell); directional, not conclusive.
* **Defense:** keep a match-local, deduplicated record of opponent river bets by size with showdown evidence (shrunk toward a conservative prior), call more often vs overbets once bluffs are observed, never move away from the prior without ≥ N observations. **Tests:** against `bluffer_low` vs `bluffer_high`, V4's river fold rate must differ in the right direction; counterfactual gap (hindsight win% minus price) per bluffer ≤ 3 points; do not over-call `pressure`.

### Also measured (lower priority)
* **Short-stack calls:** vs `pressure`'s Nash-like jams at ≤15 bb, V3.4 called 14 of 49 spots (29%) at ≤8 bb and 21 of 50 (42%) at 8–15 bb where the TASK-005 Nash table says call; 53 missed calls averaging +0.94 bb each (≈ 50 bb over 80 matches). Small in chips but tournament-relevant near the end. Use the TASK-005 tables only as a *test oracle* unless the humans approve integration.
* **Stage pattern:** V3.4 averages about +0.04 bb/hand in hands 0–39 and **−0.2 to −0.3 bb/hand in hands 40–99** vs every opponent (−0.21 to −0.30); late-match samples are small (matches end). Consistent with #1/#2 at higher blinds; not proof of adaptation.

## 6. Recommended regression suite for Codex V4 (no changes made by me)
1. Re-run the identical schedule against a frozen V4 candidate: `scripts/run_all.sh` with `V34=<V4 copy path>`, same seeds/orientations; compare per-cell pair W/D/L, don't tune on 601–640 (now development data); use fresh 641–660 for acceptance; sealed 1001–1200 only once at the end.
2. Per-opponent gates: `pressure` ≥ 0.5 pair score, `bluffer_mid/high` ≥ 0.5, no regression vs the 10 BB structure or vs TASK-004 Overfolder/Trapper (so over-correcting to call more doesn't give back the Trapper loss).
3. Behavioural metrics from `scripts/analyze_t006.py`, `decomp.py`, `extra.py`: flop-call-then-fold share, BB defend %, fold-to-3-bet %, river counterfactual gap, missed Nash calls at ≤15 bb.
4. Legality/latency regression: the 20 adversary tests plus the repo suite and the official validator.
5. Release rule: promote only on combined fresh evidence and human approval; do not delay the 5:30/6:30 PM ET gates.

## 7. Files
`opponents/`, `tests/`, `scripts/` (run_all.sh, aggregate.py, analyze_t006.py, decomp.py, extra.py, trace.py), `results/<block>_<structure>_<opp>/` (matches.csv, pairs.csv, manifest.json, summary.txt, runner_stdout.txt — raw event logs ≈ 150 MB omitted; regenerate with `run_all.sh`; each run's deterministic digest is in runner_stdout), `analysis/` (aggregate.csv/json, facing-bet, preflop, river counterfactual, examples, traces.txt), `validation/`, `SHA256SUMS.txt`.

**Not done / limits:** no stronger-than-toy opponent; adaptive tracker is shallow; river bluff share in the bluffers is low (4–13% air); counterfactual river EV is only for the last street; flat-stack and turbo are stress cases, not forecasts; optional V4 replay not performed (not authorized, V4 not frozen); Docker/0.5-CPU sandbox not tested.

`git status --short` (sandbox repo, branch `alwaleed/exploit-and-testing`): `?? benchmarks/`, `?? tests/test_adversary_opponents.py`, `?? tests/test_benchmark_opponents.py`, `?? tests/test_paired_eval.py`. No tracked file modified; `my_bots/` and `pokercore/` diff is empty.
