# TASK-CLAUDE-010 Phase A — is the checked-to "stab" signal real, and how to test a stab policy safely

Independent QA only. No strategy code, no edits to `my_bots/`, `pokercore/`, `main` or Codex files; nothing committed or pushed. Acceptance seeds 861–880 untouched; no new large benchmark (24 smoke matches on already-used seeds 801–803). Baseline: V3.4 `a5ea561`, main blob `27acb669…` (unchanged).
**This does not confirm the Phase-A "+0.30 bb/hand" as tournament EV.** It is specific to one practice opponent.

## 1. Was 641/643 a selection artefact? No, for `pressure`. Method: exact replay
V3.4 only ever stabbed with made hands (57% one pair, 43% two pair+, **0% no pair**), so the observed sample could have been biased. I therefore took **every** spot in the existing standard-blind logs where the opponent checked to V3.4 (4,185 vs pressure), including the 3,542 V3.4 checked back, and asked the opponent's own `decide()` what it does against a bet (`replay_probe.py`). The opponent cannot see V3.4's cards, so this isolates its response.

| Opponent (spots) | Fold to 0.33 / 0.5 / 0.75 / 1.0 pot | Raise at 0.5 pot | Fold at 0.5 pot where V3.4 had no pair | Fold by street at 0.5 pot (flop/turn/river) |
|---|---|---|---|---|
| pressure (4,185) | 74% / **99.9%** / 99.9% / 99.9% | 0% | 99.9% | 100 / 100 / 99.5 |
| trapper (252) | 91% at all sizes | 0% (it calls, traps later) | 95% | 84 / 100 / 98 |
| bluffer_mid (4,051) | 49% / 63% / 70% / 80% | 3.6% | 58% | 59 / 56 / 84 |
| bluffer_high (4,216) | 47% / 62% / 69% / 79% | 5.0% | 57% | 60 / 56 / 81 |
| rangebot (1,537) | 28% / 50% / 66% / 80% | 7.0% | **45%** (+8.5% raises) | 29 / 44 (14% raises) / 98.5 |

Findings:
* **pressure:** no selection effect at all; 99.9% in spots where V3.4 held nothing. But **bet size matters**: at one-third pot it calls 26% (weak pairs). Stack depth, street and board texture make no difference.
* **Other opponents:** the historical "observed" rate was off by up to ~10 points in either direction (bluffer_mid 52% observed vs 63% over all spots), and in the *new bluff region* (V3.4 with no pair) they fold less than average. A historical rate is not a forecast for a new policy.
* **River checks are weak for every practice opponent** (81–99.5% folds). All of these bots are mine and share the habit "bet value, check weak" on the river; real opponents may check hands that call. Treat as a hypothesis.

## 2. When is a stab better than checking? (modelled, assumptions explicit)
Realised chips: when V3.4 checked back the flop with no pair it still collected **39–44% of the pot** on average. A half-pot stab therefore beats checking only if `fold × pot − (1 − fold) × 0.5 pot > ~0.42 pot`, i.e. **fold rate above ~60–63%** (worst case: the bet is lost whenever called). The naive bluff break-even of 33% is the wrong bar. On the river with a hand that cannot win at showdown, checking is worth ~0, so 33% is the right bar there.
→ pressure and trapper clear the bar easily; the bluffers sit on it (57–63%); rangebot is below it on flop and turn.

## 3. Public signals available to a live bot (verified against the engine)
`pokercore/table.py`: `match_action_log` holds the last **200** public entries: blind/ante posts, every applied action **including folds**, and `show` entries with revealed cards at showdown, each with `hand_num`, `seat`, `street`. A fold that ends a hand is visible at the bot's next decision.
* I wrote a reference counter (QA code, `online_counter.py`) that counts check → hero bet → reply using only that window, processing each completed hand once (by `hand_num`) and skipping any hand cut by the window. Replayed over 120 matches it matched full-log ground truth **exactly** (2,535 opportunities, 435 stabs, 299 folds / 124 calls / 12 raises; 0 hands lost to the window). A window covers about 30 hands (6.1 entries per hand, max 18), so counts must be kept in module memory, not recomputed from the window.
* Usable signals, all public: (a) reply to hero's bet after a check, split by **bet-size bucket** and **river vs earlier**; (b) any **check-raise** (immediate caution); (c) showdowns where the opponent had checked a street and then **showed a strong hand** (trap evidence); (d) a **recent window** (last ~6 stabs) next to the lifetime rate, to catch a change of pattern. Never opponent names.
* Unobservable: what the opponent would have done in spots where hero checked. Only probing produces data.

## 4. Small samples
V3.4 today stabs ~20% of ~22 checked-to spots per match, so it sees only **~4 replies per match**.
| True fold rate | 4 of 4 fold | 6 of 6 fold | ≥5 of 6 fold |
|---|---|---|---|
| 50% | 6% | 2% | 11% |
| 62% (bluffers) | 15% | 6% | 26% |
| 80% | 41% | 26% | 66% |
| 99.9% (pressure) | 100% | 99% | 100% |
A rule like "≥5 folds in the last 6 probes, and no check-raise seen" misfires against a 62% folder about a quarter of the time, so it must keep updating and switch off when folds stop. Cold-start cost of probing a 50% folder is roughly 0.2 pot per probe under the worst-case model (about 1–1.5 bb at a 6–7 bb pot); a check-raiser costs the bet, provided the bot folds weak hands to the raise.

## 5. New benchmark-only regression opponents (original code, not strategy)
`benchmarks/opponents/_stabtest_src.py` rendered by `build_stabtests.py` into:
| Bot | After it checks and hero bets | Purpose |
|---|---|---|
| `checkfold90` | folds ~90% | stab should profit |
| `checkcall50` | calls ~50%, never raises | stab should stop / not lose |
| `checktrap` | checks strong hands 65% and check-raises them; 15% bluff raises, 20% calls | stab must not pay off |
| `shifter` | `checkfold90` until hero has stabbed 4 times in the match, then `checktrap` | pattern change after repeated probes |
Plus existing: `pressure` (99.9%), `trapper`, `rangebot` (balanced), `caller` (never folds), `overfolder`. Cold start is covered by the first 20 hands of every match (reported separately by the audit tool).
Validation: official validator passes for all four; `tests/test_stabtest_opponents.py` 12 tests (legal actions on 1,369 real engine states with the fallback bypassed, all-in/short-stack boundaries, determinism, independence from hand-id prefix / bot names / opponent hole-card field, measured response rates, shifter switch and per-match reset, one stab counted once); whole suite **135 tests OK**; 24 smoke matches vs V3.4: 0 errors, timeouts or restarts.
`benchmarks/stab_audit.py <suite_out_dir>` (portable) prints per opponent: checked-to spots, stab rate by street, reply fold/call/raise, realised bb per stab from the decision point, the first-20-hands split, and hero's response to raises.

## 6. Pass/fail gates I will apply to a frozen V6-Stab (seeds 861–880, both seats, standard blinds)
1. Validator, tests, 0 errors/timeouts, latency; deals identical to the V3.4 run (`compare_candidates.py` must report 0 mismatches).
2. Better than V3.4 vs `pressure`, `checkfold90`, `trapper` in pairs and in bb per stab.
3. Not worse than V3.4 vs `rangebot`, `bluffer_mid`, `bluffer_high`, `checkcall50`, `caller` (pairs and match wins); stab rate must fall when replies are calls.
4. vs `checktrap` and `shifter`: stab rate after observed check-raises must drop, and losses in raised pots must not exceed V3.4's.
5. Early-match (first 20 hands) cost reported; no new bets below ~0.5 pot justified by the pressure data.
6. Any failure, or gains only against `pressure`: **keep V3.4**.

## Status
Phase B NOT RUN: no frozen V6-Stab has been shared. Files (not committed): 4 opponent folders, source, builder, test, `stab_audit.py`; analysis scripts and outputs are in the ZIP.
