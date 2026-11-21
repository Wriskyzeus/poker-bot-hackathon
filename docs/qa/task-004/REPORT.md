# TASK-CLAUDE-004 report — V3.4 vs the two toy opponents

**Status:** local analysis only. Nothing committed, pushed or merged by this task. No strategy file touched.
**Caveat first:** `overfolder` and `trapper` are caricatures. Neither ever bluffs, so some "leaks" below are leaks *only against value-only bettors*. Treat them as hypotheses to test, not as proof of tournament weakness.

## Provenance
- Bot under test: committed V3.4, `origin/feature/strategy` tip `a5ea561ff5b70d5a17533579bfc6557b2979622b` (verified). Disposable copy of `my_bots/uo_monte` at `/tmp/v34/uo_monte_v34`; `bot.py` SHA-256 `e887f6a38ef936300a0c2a556863d5da61b6fc6e1dcc4b23a036ff1ec5801040` matches `git show a5ea561:my_bots/uo_monte/bot.py`. The copy passes `pokercore/validator.py` (4/4).
- Opponents: `benchmarks/opponents/overfolder` (bot.py SHA-256 `05ec9ac9…e9ff4`) and `trapper`, from the TASK-003 package. Harness: TASK-003 `paired_eval.py` (45 + 17 tests pass).
- Official runner: `play.py` (core hash `2687febda342c653`), single job (`--jobs 1`), 2-core sandbox machine. Seeds 1001–1200 never used.

## Commands (all in `scripts/run_all.sh`)
`python benchmarks/paired_eval.py /tmp/v34/uo_monte_v34 benchmarks/opponents/<opp> --seeds <301-320|321-340> <setting args> --keep-logs --out-dir <dir>`
Settings used (only flags the official runner supports): `--blinds standard --stack 10000`; `--blinds turbo --stack 10000`; `--blinds 100/200/20 --stack 2000` (flat, 10 big blinds, ante). Presets scale with `--stack`, so a smaller stack alone is NOT a short-stack test; the flat structure is.
Each seed is played twice with seats swapped. 12 runs, 480 matches, 240 pairs per opponent, 0 timeouts / 0 errors / 0 restarts / 0 incomplete.

## Results (V3.4 is "A")
| Block | Setting | Opponent | Pairs W/D/L | Pair score (95% bootstrap) | Match wins |
|---|---|---|---|---|---|
| dev 301–320 | flat 100/200/20, 2,000 stacks (10 bb) | overfolder | 10/9/1 | 0.725 (0.60–0.85) | 29/40 |
| dev 301–320 | flat 100/200/20, 2,000 stacks (10 bb) | trapper | 13/7/0 | 0.825 (0.72–0.93) | 33/40 |
| dev 301–320 | standard blinds, 10,000 stacks | overfolder | 16/3/1 | 0.875 (0.75–0.97) | 35/40 |
| dev 301–320 | standard blinds, 10,000 stacks | trapper | 18/1/1 | 0.925 (0.80–1.00) | 37/40 |
| dev 301–320 | turbo blinds (level every 10 hands), 10,000 | overfolder | 15/5/0 | 0.875 (0.78–0.95) | 35/40 |
| dev 301–320 | turbo blinds (level every 10 hands), 10,000 | trapper | 13/7/0 | 0.825 (0.72–0.93) | 33/40 |
| holdout 321–340 | flat 100/200/20, 2,000 stacks (10 bb) | overfolder | 14/6/0 | 0.850 (0.75–0.95) | 34/40 |
| holdout 321–340 | flat 100/200/20, 2,000 stacks (10 bb) | trapper | 16/4/0 | 0.900 (0.80–0.97) | 36/40 |
| holdout 321–340 | standard blinds, 10,000 stacks | overfolder | 15/4/1 | 0.850 (0.72–0.95) | 34/40 |
| holdout 321–340 | standard blinds, 10,000 stacks | trapper | 13/7/0 | 0.825 (0.72–0.93) | 33/40 |
| holdout 321–340 | turbo blinds (level every 10 hands), 10,000 | overfolder | 15/5/0 | 0.875 (0.78–0.97) | 35/40 |
| holdout 321–340 | turbo blinds (level every 10 hands), 10,000 | trapper | 12/8/0 | 0.800 (0.68–0.90) | 32/40 |

**Totals over all 12 runs:** vs overfolder 202/240 matches, pairs 85W/32D/3L; vs trapper 204/240 matches, pairs 85W/34D/1L. Dev and holdout agree within noise (no sign of tuning to a block, but V3.4 was not tuned on these anyway). Intervals resample whole seeds; with 20 pairs per block they are wide. Per-run digests are in `digests.txt`; manifests in `results/*/manifest.json`.

## Observed chips (observational path accounting, NOT counterfactual EV)
Totals over all 12 runs (about 17,700 hands vs each opponent): V3.4 nets +1,272,000 vs overfolder and +1,216,000 vs trapper (every match is zero-sum 10,000 or 2,000 per match). Timing from the per-decision logs: V3.4 decision p95 about 9–10 ms, max 27 ms (single job; real 0.5-core Docker limits still untested).

## Top three weaknesses exposed (with proposed tests, not code)
**1. Float-and-fold: calling flop/turn bets with no pair and no draw, then giving up.**
- 426 such calls vs overfolder and 196 vs trapper. 72–73% of them were followed by a later fold, so those call chips (about 141,700 and 100,100) bought nothing. Flush/straight-draw calls: 187 and 137 calls, about 60% later folded.
- Root cause hypothesis, consistent with earlier notes: equity against a *random* hand is not equity against a hand that bets. docs/testing.md already records this for river calls (V3.0/V3.1 reviews). V3.2 restrained flop/turn *re-raises*, but flop/turn *calls* look untouched.
- Proposed interface for Codex: a pure function `bet_range_discount(history, street, bet_fraction) -> multiplier` built from showdown reveals in `match_action_log`. Tests: (a) history where the opponent's bets always show pair+ and the hero holds two overcards facing a half-pot flop bet: expect fold; (b) Aggressive-style history with shown bluffs: expect call; (c) no history: unchanged from V3.4 (determinism, no new latency above 1 ms).

**2. River call-downs with one pair or worse into value-only bettors.**
- Calls on the river with top pair or worse: 0 wins in 77 calls vs overfolder (hand net -192,909) and 1 in 34 vs trapper (-114,139). Calls with two pair or better are fine (vs trapper 67/114 won, +77,586).
- V3.1 added opponent-weighted river defence, but its priors are conservative, so it adapts slowly. Proposed tests: river facing a pot-size bet with top pair after a history of shown two-pair+ river bets must fold; after a history of shown missed draws must call. Compare earlier numbers: V3.1/V3.3 reports show Aggressive river calls profitable (+67,237), so the fix must stay opponent-conditional.

**3. Never folds, never re-raises when its bet is raised (trapper).**
- 41 of V3.4's flop/turn/river bets were raised by the trapper. In all 41 the trapper held trips, a straight, a flush or better. V3.4 called 38 times, never folded and never re-raised. Net in those hands: -46,164. The costly ones are two-pair hands on wet boards (12 hands, -47,683), e.g. seed 337 (two pair vs a made straight) and seed 319 (flush vs quads).
- This matches the earlier record that thin or medium value bets provoke check-raises (V3.4 reduced river check-raise losses 13,004 to 7,884 but holdout regressed). Proposed tests: a turn raise facing the hero's bet on a four-flush/four-straight board with two pair must fold against an opponent whose raises have always shown strong hands; must call vs an opponent whose raises have shown bluffs.

**Secondary observation (already addressed by V3.5):** vs overfolder, V3.4 checked about 80% of flop and 89% of turn free-check spots; in about 800 spots per 20 seeds the opponent's hand would fold to a real bet. That is the opportunity V3.5 targets (18 extra bets, 15 folds in Codex's own diagnostic). V3.4 already wins 84% of matches vs this toy, so the upside is mainly chips, not match wins.

## Representative hands (all in `analysis_hands.json`)
- Pair vs pair, three streets of check-call then a 3,399 river call: -7,648 (seed 309, overfolder).
- Two pair raised and re-raised into a made straight, river bet called: -8,450 (seed 337, trapper).
- Pocket pair flop call, turn call, all-in river call vs two pair: -7,050 (seed 308, overfolder).

## Limitations
- Toy opponents, not a field. Hand-net numbers include earlier-street chips, so they overstate the cost of a single call. "No pair, no draw" uses a simple draw detector (4 to a flush or straight with a hole card). Analysis reads engine logs that contain hole cards: offline only.
- Short-stack case is flat 10 bb only; no sub-5 bb test. Docker timing untested.
- TASK-003 commit/push is awaiting Alwaleed's confirmation (hash not yet received when this was written).

## git status --short
`benchmarks/` and tests from TASK-003 remain unpublished in my sandbox copy; TASK-004 created no repository files (all outputs under `/tmp`, packaged here).
