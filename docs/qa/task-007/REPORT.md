# TASK-CLAUDE-007 — Independent QA: math audit, a structurally different opponent, fresh-seed tests

Author: Claude (independent QA, `alwaleed/exploit-and-testing`, local). Subject: committed V3.4 `a5ea561f…` (disposable copy, `bot.py` sha256 `e887f6a3…`). `my_bots/`, `pokercore/`, Codex worktrees, public `main` and sealed seeds 1001–1200 untouched. V5 comparison **not done** (no authorized frozen candidate yet).

## 0. TASK-006 publication status
Alwaleed approved the scoped publish. I fast-forwarded my sandbox to the remote tip `421b70e` (its six TASK-003 files were byte-identical to my copies) and made **one local commit `8f7e61a`** with exactly 14 benchmark-only files: `benchmarks/opponents/_adversary_src.py`, `build_adversaries.py`, 5 rendered `bot.py` (bluffer_low/mid/high, pressure, adaptive), `tests/test_adversary_opponents.py`, and 6 scripts in `benchmarks/task006/`. (I said "17" when asking; the correct count is 14.) **The push from my session was refused by GitHub** (repository not authorized for this session), so the commit is supplied as `0001-Add-TASK-CLAUDE-006-...patch` for Alwaleed to apply with `git am` and push. No raw logs, results, reports or secrets are in it. Until he pushes, **nothing new is published**.

## 1. Audit of TASK-006 claims (corrections first)
### 1a. Minimum-defence frequency: TASK-006 was WRONG
TASK-006 quoted 73% (BB vs 2.2 bb open) and 67% (SB vs 3-bet). Those numbers are `1 − required equity`, not MDF. Exact values (`scripts/audit_math.py`, `analysis/mdf_exact.json`; antes in bb):

| Spot | Call price | Required equity | Bluff break-even fold | **MDF (defend)** |
|---|---|---|---|---|
| BB vs 2.0 bb open, no ante | 1.0 | 25.0% | 50.0% | **50.0%** |
| BB vs 2.2 bb open, no ante / 0.1 ante | 1.2 | 27.3% / 26.1% | 53.1% / 50.0% | **46.9% / 50.0%** |
| BB vs 2.5 / 3.0 bb open, no ante | 1.5 / 2.0 | 30.0% / 33.3% | 57.1% / 62.5% | **42.9% / 37.5%** |
| SB opened 2.2, faces 3-bet to 6.6, no ante / 0.1 | 4.4 | 33.3% / 32.8% | 63.6% / 62.2% | **36.4% / 37.8%** |

MDF = pot before the bet / (pot before + chips the bettor adds); it makes a pure bluff break even and ignores position, equity realisation and the bettor's value range. V3.4's observed defence vs `pressure` (BB 44% vs 2.2 bb opens; SB 38% vs 3-bets) is therefore **at or near MDF**. TASK-006 weakness #2 ("over-folding") is **withdrawn as stated**.

### 1b. Flop calls: TASK-006 overstated the harm
"Flop-call-then-fold, −3.4 to −5.2 bb/hand" measured whole-hand results (including preflop chips) and is not proof the calls were wrong. Two decision-level tests on the TASK-006 standard logs (2,360 V3.4 flop calls):
* **Price test** (hindsight equity vs the bettor's actual hand, 100% realisation): equity 39.3% vs price 25.2% → +2.1 bb per call; even calls later abandoned had 33.1% vs 25.4%. Upper bound, because V3.4 does not realise all of it.
* **Realised EV of the call decision** (final stack − stack just before calling; folding = 0): **−1.07 bb per call, 95% bootstrap CI [−1.80, −0.22]**; per opponent all CIs include 0. → a **modest** leak (the equity is lost through later folds), not the dominant one. Downgraded.

### 1c. Other checks
* Denominators: facing-bet tables count V3.4 decisions; river counterfactuals count V3.4 river decisions facing a bet with a 5-card board. Hindsight hole cards come from the runner logs **after** matches; no bot reads them (tests assert the bots ignore the `hole_cards` field; the runner sends `None`).
* Intended vs realised bluffing (TASK-006 bots): measured river air-bluff share 4% / 10% / 13% (low/mid/high) vs the intended ~25–35%: a documented gap; the bluffers are value-heavy on the river.

## 2. New opponent: `rangebot` (genuinely independent)
`benchmarks/opponents/rangebot/bot.py` shares no code with the TASK-006 family. Decision structure: **equity vs an estimated range** with eval7 Monte Carlo on public information only (169-class preflop table built at import, ~1 s); BB defence computed from the exact MDF of the actual open size; 3-bets value plus Ace-blocker bluffs (~2:1); mixed limp / 2x / 2.5x / 3x opens; 4-bets; ≤12 bb push/fold with equity vs an assumed jam range; postflop range narrowing by bet size/street, pot-odds calls, value raises, OOP check-raise traps, bluffs chosen by draw potential/blockers at size-linked frequency `s/(1+2s)`; board-wetness sizing 0.33–1.4× pot. Deterministic (hash-seeded), imports `eval7`, `random`, `zlib` only. Designed stress test; non-adaptive; crude range model.

**Validation:** official `make validate` passes (`validation/validate_rangebot.txt`); `tests/test_rangebot.py` 9 tests (imports/forbidden tokens, independence from the TASK-006 source, legal actions on 1,500 real engine states via raw functions, determinism, ignores opponent `hole_cards` field, latency, variety, exact MDF formula, ranking sanity, warmup, short-stack jam/fold). Whole suite **120 tests OK**. 240 rangebot matches: 0 errors / timeouts / restarts; max think 18 ms.

## 3. Fresh-seed benchmark (dev 761–780, frozen holdout 781–800; both seats; standard blinds; diagnostics separate)
640 matches (16 blocks × 40), 320 pairs, 0 errors / timeouts / restarts. (`results/*/`, `analysis/aggregate.csv`.)

| Opponent (standard) | Dev W/D/L | Holdout W/D/L | Combined | V3.4 match wins |
|---|---|---|---|---|
| **rangebot** | 2/15/3 | 5/10/5 | 7/25/8 | 39/80 |
| pressure | 1/13/6 | 2/7/11 | **3/20/17** | 26/80 |
| bluffer_high | 2/13/5 | 1/11/8 | 3/24/13 | 30/80 |
| bluffer_mid | 2/13/5 | 2/10/8 | 4/23/13 | 31/80 |
| adaptive | 4/10/6 | 2/11/7 | 6/21/13 | 33/80 |
| bluffer_low | 2/14/4 | 2/14/4 | 4/28/8 | 36/80 |
| rangebot turbo (diag.) | 5/8/7 | 1/12/7 | 6/20/14 | 32/80 |
| rangebot flat 10 bb+ante (diag.) | 5/10/5 | 2/13/5 | 7/23/10 | 37/80 |

* **TASK-006 result replicates on fresh seeds:** V3.4 vs the five TASK-006 bots, standard: 20 W / 116 D / 64 L.
* **rangebot is roughly even with V3.4** under standard blinds and beats it in turbo (6/20/14). It is not an easy bot. rangebot does not adapt, so the early/mid/late adaptation review applies only to the TASK-006 `adaptive` bot (see TASK-006: no adaptation-specific edge found).

## 4. Top three remaining exploits (ranked: observed harm first, then hypothetical risk)
### #1 Observed + replicated: V3.4 folds river overbets regardless of how often the bettor bluffs
Exact hindsight counterfactual (river is the last street). Against **bluffer_high**, V3.4's folds to bets >0.9× pot would have won **42.0% vs a 36.1% price: +6.56 bb per fold, 95% CI [2.0, 11.6], n=106** on fresh seeds (TASK-006: +6.95, n=79). Against value-heavy bettors the same folds are correct: rangebot 3.8% (−20.6 bb), pressure 5.2%, bluffer_low/mid 4.8–6.8%. V3.4's calls are +EV in every cell (`analysis/river_cf_t007.txt`). **Lesson:** the fix must be opponent-conditional (match-local evidence of river bluffs from showdowns, shrunk to a conservative prior), not a blanket loosening, which would lose to rangebot/pressure. **Regression case:** V5 vs bluffer_high and rangebot on 761–800: fold-counterfactual EV for >0.9-pot river bets ≥ 0 vs bluffer_high **and** no worse than V3.4 vs rangebot/pressure.

### #2 Observed + replicated, mechanism only partly identified: losing to positional preflop pressure
`pressure` beats V3.4 3/20/17 on fresh seeds (holdout 2/7/11) and 4/21/15 in TASK-006. Since defence frequencies are near MDF (§1a), "fold less" is not shown to be the fix. What the TASK-006 logs show: pots that end preflop net **−831 bb vs pressure** over 80 matches, against **+14 to +122 bb** vs each bluffer; V3.4 re-raises only ~6% of pressure's opens (152/2,421) and rarely 4-bets, so `pressure` keeps fold equity at low risk. Hypothesis (not proven): V3.4's preflop **passivity** (few 3-bets/4-bets) rather than its folding is the lever. **Regression case:** paired V5 vs `pressure` on 761–800 (pair score ≥0.5 target; now 0.325), plus a spot table logging V5's 3-bet/4-bet frequency vs 2.2 bb opens and 3× 3-bets; reject a V5 that wins vs pressure but drops vs rangebot.

### #3 Hypothetical risk (predictability), mixed evidence: V3.4 almost never folds after its own bet is raised
Fresh seeds: **4 folds in 221 spots (1.8%)**. Against these balanced raisers that is profitable (continuing hands +3.4 bb on average, raisers held one pair 68 times), but against a value-only raiser it was costly (TASK-004 Trapper: 38/41 calls, −46,164 chips). An opponent who raises only strong hands extracts maximum value. **Regression case:** V5 vs Trapper and vs rangebot: fold-to-raise frequency > 0 when the raise is large and showdowns have shown only value, without losing the current gain vs balanced raisers.

**Lower priority (hypothetical):** V3.4's BB defence is **size-blind**: 49–52% against rangebot's 2.0x / 2.5x / 3.0x opens (exact MDF 50% / 43% / 38%), so it over-defends large opens. Harmless against rangebot (its sizes carry no information) but exploitable by an opponent who sizes up with value. Downgraded from TASK-006: flop calls (−1.07 bb/call) and preflop over-folding (withdrawn).

## 5. Recommendation
1. **Keep V3.4 as the protected release** unless a frozen V5 beats it on these fresh seeds without regressions; this audit found no reason to rush a change before 5:30 PM ET.
2. For V5 review, prioritise #1 (opponent-conditional river overbet defence) and #2 (more preflop re-raising vs aggressive openers), each gated by the paired schedule in `scripts/run_all.sh` (swap the `V34=` path for the frozen V5 copy). Treat 761–780 as development, 781–800 as the holdout; once used for tuning, holdout becomes development (document it); never use 1001–1200 for iteration.
3. Don't adopt fixes judged only against one toy; rangebot is the check that a looser policy doesn't backfire.

## 6. Limits
No V5 comparison yet (no authorized frozen candidate). rangebot is a simple, non-adaptive model whose river betting ended up value-heavy in practice (V3.4's folds vs it are correct). Hindsight analyses are only exact on the river. Docker/0.5-CPU sandbox untested. Raw logs (~150 MB) omitted; rerun `scripts/run_all.sh` to regenerate (deterministic digests in each `runner_stdout.txt`).

## 7. Files and Git
`opponents/rangebot/bot.py` (sha256 `864e506d…`), `tests/test_rangebot.py` (`bc04617c…`), `scripts/` (run_all.sh, aggregate.py, audit_math.py, flopcall_equity.py, flopcall_realized.py, analyze_t007.py), `results/<block>_<structure>_<opp>/` (matches/pairs CSV, manifest with full seed list and both orientations, summary, runner stdout), `analysis/`, `validation/`, `SHA256SUMS.txt`. Plus the TASK-006 patch file for `git am`.

`git status --short` (sandbox, branch `alwaleed/exploit-and-testing`, HEAD `8f7e61a` local-only, remote still `421b70e`): `?? benchmarks/opponents/rangebot/`, `?? tests/test_rangebot.py`. TASK-007 files are **not committed**; publishing them needs Alwaleed's separate approval.
