# UO-Monte Combined Final Report: Bot Design, Testing and Release

November 21, 2026 · Alwaleed Aljumaah

UO-Monte entered the tournament with V3.4, a fast rule-based heads-up No-Limit Hold'em agent, because no later variant reliably beat it on fresh paired-seat tests. This report combines the team's *UO-Monte Final Technical Report* (bot design, Codex's final candidate results, submission) with the record of the independent QA work done with Claude (practice opponents, benchmarks, audits, corrections).

## Where things stand

The release is committed V3.4, unchanged on public `main`, and it passed every release check run in this session. No later version (V3.5 through V5) beat it in fair testing. Codex's final V5 and V6 candidates were tested on Codex's own holdouts and none was adopted; none was shared for independent acceptance.

- **Release bot:** `my_bots/uo_monte/bot.py`, git blob `27acb669ee3ac35172a88293c198182b56db0f78`, sha256 starting `e887f6a3`, identical to commit `a5ea561` on `feature/strategy`. Last checked with `main` at `830089a`.
- **Release gate verdict:** GO. Official validator passed, imports are only `bisect`, `itertools`, `random`, `eval7`, 180 fresh-seed matches and 20,000 randomized edge-case states produced zero errors, timeouts or illegal actions. Slowest decision 71 ms against a 2,000 ms limit.
- **Expected strength:** dominant against simple bots, about even against the most balanced practice opponent, slightly behind against bluff-capable and preflop-pressure opponents. Real-field placement is unknown.
- **QA code:** branch `alwaleed/exploit-and-testing` holds the harness, thirteen practice opponents, tests, comparison tools and this `docs/qa/` record.

Open items at the end of the session:

- Submission form: the team reports it was sent with team identifier `uo_monte`; the receipt has not been independently checked.
- Independent acceptance of a frozen Codex candidate on seeds 861–880 was never run; those seeds are still unused.
- The official Docker sandbox at 0.5 CPU was never tested.

## Project setup

Team UO-Monte entered the IEEE uOttawa × LARUS Poker Bot Hackathon on November 21, 2026: a heads-up No-Limit Texas Hold'em bot written as one `decide(game_state)` function.

| Who | Role |
| --- | --- |
| Toufic Haddad with Codex CLI | Owns the bot (`my_bots/uo_monte/bot.py`) on branch `feature/strategy` |
| Alwaleed Aljumaah with Claude | Independent QA, research, benchmarks and practice opponents on branch `alwaleed/exploit-and-testing` |
| ChatGPT | Coordinator: reviews evidence and assigns tasks through `HANDOFF.md` on `main` |
| The two humans | Make every final decision; approve every commit, push and release |

**Tournament format.** Every bot plays every other bot. Each pairing is two freezeout matches with the same cards and seats swapped: win both to win the pairing, one each is a draw. Matches start at 10,000 chips with blinds rising every 20 hands (25/50 up, antes from level 6). The top four go to a knockout final.

**Bot limits.** Python 3.10; imports limited to the standard library, `eval7`, `numpy`, `scipy`, `treys`, `scikit-learn`; 2,000 ms per decision, 0.5 CPU, 768 MB; no network, file writes, subprocesses, threads, `eval`/`exec` or hidden cards. Raise amounts are total street bets. An exception or timeout folds the hand.

**Deadlines.** Submission 6:30 PM Eastern; the team aimed to freeze by 5:30 PM.

**QA working rules.** No edits to the bot, `pokercore/`, Codex's branches or `main`. No commit or push without Alwaleed's explicit approval. Sealed seeds 1001–1200 never used. Bots use public game state only; opponent cards from logs are for offline analysis only. No copied finalist bots or unlicensed code.

## Bot versions

V3.4 stayed the release because every later experiment either tied it or lost to it on fresh paired seeds. The later-version figures are Codex's results as recorded in `HANDOFF.md` and the technical report; the QA workstream did not test those versions.

| Version | What it tried | Result vs V3.4 (match wins) | Outcome |
| --- | --- | --- | --- |
| Starter template | Kit default bot, originally on `main` | not compared | Replaced by V3.4 on `main` |
| V3.2 (`cfab27c`) | Stack-commitment logic | earlier checkpoint | Superseded |
| V3.3 (`8fe2590`) | Next checkpoint | earlier checkpoint | Superseded |
| **V3.4 (`a5ea561`)** | Preflop score thresholds, Monte Carlo equity with `eval7`, river aggression heuristics from the match log | baseline | **Released on `main`** |
| V3.5 | Extra semi-bluffs | 310/400 vs 310/400, identical decisions on the standard field | Not adopted |
| V3.6 | Preflop, 3-bet and effective-stack changes | 318/400 vs 316/400; short-stack stress 61/84 vs 56/84; worse vs Aggressive on holdout | Not adopted |
| V3.6.1 | Follow-up to V3.6 | 154/200 vs 155/200; short-stack 45/64 vs 48/64 | Not adopted |
| V3.7 | Smaller bet sizes | 315/400 vs 314/400; only 141 of 19,892 actions changed | Not adopted |
| V4 | Match-local opponent tracking and action-EV defence | 319/400 vs 321/400; later 307/400 vs 304/400 with a flawed re-raise EV found | Not adopted |
| V5-P / V5-F | Preflop defence / flop-turn continuation changes | 478/800 and 483/800 vs 483/800 | Not adopted |
| V5-R, V5-S, V5-A, V6-Stab | River overbet defence, selective aggression, checked-to stab | see final holdout comparisons below | Not adopted; not independently tested |

**Final holdout comparisons (Codex, from the technical report).** Each row uses its own matched-seat holdout, opponent set and denominator, so compare only within a row.

| Candidate | V3.4 wins | Candidate wins | Main observation |
| --- | --- | --- | --- |
| V5-P: broader preflop defence | 233/400 | 228/400 | More defence hurt total results |
| V5-F: flop/turn folds | 233/400 | 235/400 | Small gain; regressions against adversarial opponents |
| V5-R: river bluff model | 251/400 | 251/400 | No decisions changed |
| V5-S / V5-A: sizing / 3-bets | 260/400 | 258 and 260 of 400 | Sizing lost; the 3-bet model did not fire |
| V6-Stab: checked-to bets | 253/400 | 257/400 | +4 overall, but regressions vs rangebot and the QA opponents |
| V6-P: preflop architecture | 242/400 | 245/400 | Mixed; 8 bb stress worsened |
| V6-Protection: value bets | 63/108 | 60/108 | Full-match bb/hand also fell |
| Final price-edge correction | 33/54 | 33/54 | Rare, valid error; no change in winners |

The release rule the team applied: promote a strategy only if it improves complete-match results across varied opponents without significant regressions, illegal actions, crashes or timing risk. Gains on selected hands are not enough.

## Task-by-task record

Ten QA tasks and one release audit were completed. Each delivered a report and a package for the coordinator; all are in this folder.

| Task | Goal | Work done | Result |
| --- | --- | --- | --- |
| TASK-001 | Initial review | Read-only review of the bot and benchmark claims | Version comparisons within noise; opponent statistics mixed situations |
| TASK-002 | Fair way to compare bots | Built `benchmarks/paired_eval.py`: same seed played twice with seats swapped, pair scoring, CSV/JSON outputs; 25 tests | Committed |
| TASK-003 | Harden the harness; first practice opponents | Match status and consistency checks, duplicate detection, rescoring, sealed-seed guard, seed-clustered bootstrap intervals; wrote `overfolder` and `trapper`; 45 + 17 tests | Committed |
| TASK-004 | Stress-test V3.4 | 480 matches (240 pairs), seeds 301–340, standard, turbo and 10 bb + ante | V3.4 won 202/240 vs Overfolder and 204/240 vs Trapper; three weakness hypotheses |
| TASK-005 | Can open-source solvers or charts help, legally? | Audited six repositories and licences; wrote an own push/fold Nash solver and a 169×169 equity matrix; 18 tables for 3–15 bb with and without antes | Chart swap NO-GO: V3.4 loses only 0.005–0.047 bb per short-stack spot; nothing third-party incorporated |
| TASK-006 | Opponents that bluff, pressure and adapt | Five bots from one source (`bluffer_low/mid/high`, `pressure`, `adaptive`); 20 tests; 1,200 matches on seeds 601–640 | V3.4 behind under standard blinds: 6/62/32 pairs on dev, 13/61/26 on holdout |
| TASK-007 | Audit TASK-006 and add a different opponent | Recomputed pot odds and minimum defence; wrote independent `rangebot`; 640 matches on seeds 761–800 | Two TASK-006 claims corrected; losses to TASK-006 bots replicated; `rangebot` about even |
| Release gate | Is `main` safe to ship? | Blob identity, official validator, static rule check, 180 matches on seeds 801–810, 20,000 fuzzed states, re-audit of earlier statistics | GO for V3.4 |
| TASK-008 | Make the opponents usable by Codex | Opponent randomness re-keyed to the hand number; portable `run_suite.sh`, `compare_candidates.py`, test fixture, handoff notes | Committed |
| TASK-009 Phase A | Why does V3.4 lose to `pressure`? | Mined 180 existing matches (14,899 hands); no new matches | Three ranked weaknesses; biggest is not betting when checked to |
| TASK-010 Phase A | Is the checked-to signal real and safe to exploit? | Replayed opponents' own code at every checked-to spot; validated a public-log counter; wrote four regression opponents and `stab_audit.py` | Signal real for `pressure`, not for stronger opponents |

Phase B of TASK-008, 009 and 010 (independent acceptance of a frozen Codex candidate on seeds 861–880) was never run because no candidate was shared.

## How V3.4 works

V3.4 is a rule-based policy, not a solver: a preflop hand score, bounded Monte Carlo equity after the flop, pot-odds and effective-stack checks, and limited reads from public opponent actions. It uses no AI model at runtime; AI tools were used only offline to write and test code.

**Decision cycle.** The organizer engine sends a game state (own cards, board, pot, stacks, action logs) to `decide(game_state)`, which routes to the preflop or postflop logic and returns fold, check, call, raise-to-total or all-in. The engine repeats this for every decision and never reveals the opponent's hidden cards.

| Layer | What V3.4 does |
| --- | --- |
| Preflop | A compact score rewards pairs, high cards, suitedness and connectedness. Position, stack in big blinds, open size and the opponent's action history adjust opening, calling, re-raising and short-stack shoves. |
| Flop / turn | Seeded `eval7` simulations estimate showdown equity. Facing a bet, the bot weighs price, aggression, hand class, draws and stack commitment. |
| River | A range-conditioned showdown estimate plus observed public aggression guide calls and raises; a separate routine chooses between smaller and larger value bets after checks. |
| Safety | A `_respond` helper converts every request into a legal action with the engine's semantics. |

**Equity.** Each trial deals a random unseen opponent hand and the missing board cards, ranks both with `eval7`, and scores (wins + 0.5 × ties) / trials. Trial counts are capped to stay inside the 2-second limit. This estimates equity against a random hand, which is optimistic against value-heavy betting.

**Pot odds.** Calling c into a contestable pot P breaks even at c / (P + c). Effective stacks matter: an opponent's overbet beyond our stack is returned, so the real price can be far smaller than the bet looks.

**Opponent evidence.** Observed preflop raises and calls and postflop aggression shift ranges conservatively. The public `match_action_log` keeps only the last 200 entries (about 30 hands), so V3.4 forgets older history.

## Practice opponents built

Thirteen original, benchmark-only opponents were written to attack V3.4 from different angles; none copies another team's bot or unlicensed code, and all use only the public game state.

| Opponent | Task | Style | Purpose |
| --- | --- | --- | --- |
| `overfolder` | 003 | Folds too much, never bluffs | Does V3.4 steal and value-bet enough? |
| `trapper` | 003 | Slowplays strong hands, then raises big; never bluffs | Does V3.4 pay off traps? |
| `bluffer_low` / `bluffer_mid` / `bluffer_high` | 006 | Value bets plus bluffs at 0.5×, 1×, 1.6× frequency; overbet rivers; check-raises | Can V3.4 tell bluffs from value? |
| `pressure` | 006 | Opens about 80% of buttons, frequent 3-bets and 4-bets, push/fold at 15 bb or less | Preflop and positional pressure |
| `adaptive` | 006 | `bluffer_mid` plus a match-local tracker of V3.4's fold rates | Does V3.4 get exploited by adaptation? |
| `rangebot` | 007 | Independent code: equity against an estimated range, defence from minimum-defence maths, mixed sizes | A competent, balanced opponent |
| `checkfold90` | 010 | After checking, folds about 90% to a bet | A stab policy should profit |
| `checkcall50` | 010 | After checking, calls about 50% | A stab policy must not lose |
| `checktrap` | 010 | Checks strong hands and check-raises; some bluff raises | A stab policy must not pay off |
| `shifter` | 010 | Acts like `checkfold90` until bet into 4 times, then like `checktrap` | Detecting a change of pattern |

The TASK-006 bots share one source file. Opponent random choices depend only on the hand number, own cards and board, so two versions of our bot face identical opponent behaviour.

## Tools and tests

| Tool | Purpose |
| --- | --- |
| `benchmarks/paired_eval.py` | Plays each seed twice with seats swapped; per-match status and consistency checks (chips conserved, one winner); pair W/D/L; seed-clustered bootstrap intervals; refuses sealed seeds 1001–1200 |
| `benchmarks/run_suite.sh` | Runs one bot folder against a list of opponents on a seed range; portable paths |
| `benchmarks/compare_candidates.py` | Compares two suite runs per opponent and checks from the logs that both saw identical deals and hand ids |
| `benchmarks/stab_audit.py` | Bets after an opponent check: rate by street, opponent's reply, realised bb per bet, first-20-hands cost |
| `build_adversaries.py`, `build_stabtests.py` | Render opponent folders from their single source; a test fails if a folder drifts |
| `tests/fixtures/engine_states.json.gz` | 1,369 real engine game states (68 KB) so legality tests run anywhere |

| Test file | Tests | Covers |
| --- | --- | --- |
| `test_paired_eval.py` | 45 | Seed parsing, pairing, scoring, bad or incomplete matches, sealed seeds |
| `test_benchmark_opponents.py` | 17 | Overfolder and Trapper legality and behaviour |
| `test_adversary_opponents.py` | 22 | Imports, no hidden-card access, legal actions on real states, determinism, canonical hand ids, adaptive tracker |
| `test_rangebot.py` | 10 | Same checks plus the minimum-defence formula and push/fold |
| `test_stabtest_opponents.py` | 12 | Response rates, shifter switch and reset, all-in boundaries |

Whole suite on the QA branch at the end: 135 tests passing (the 106 above plus 29 older bot tests already on that branch); every opponent passes the official `make validate`.

## Findings about V3.4

V3.4 is reliable and beats simple opponents clearly, but loses to bluff-capable and preflop-pressure styles under standard blinds. Its biggest measured leaks are opponent-specific, which is why no blanket fix has helped.

**V3.4 duplicate pairs W/D/L, standard blinds.**

| Opponent | Seeds 601–640 | Seeds 761–800 | Seeds 801–810 |
| --- | --- | --- | --- |
| caller | – | – | 10/0/0 |
| trapper | 204/240 match wins in TASK-004 | – | 8/2/0 |
| overfolder | 202/240 match wins in TASK-004 | – | 6/4/0 |
| rangebot | – | 7/25/8 | 2/7/1 |
| bluffer_low | 4/26/10 | 4/28/8 | – |
| bluffer_mid | 5/25/10 | 4/23/13 | – |
| bluffer_high | 2/26/12 | 3/24/13 | 2/6/2 |
| adaptive | 4/25/11 | 6/21/13 | – |
| pressure | 4/21/15 | 3/20/17 | 3/4/3 |

Pooled over three seed blocks, V3.4 vs `pressure` is 10 W / 45 D / 35 L (sign test p = 0.0003). With 10 bb flat stacks plus ante, V3.4 was even or ahead against every TASK-006 opponent.

**Weaknesses, ranked by measured evidence.**

1. **Rarely bets when the opponent checks to it.** After a check, V3.4 bets 22% of flops, 14% of turns, 5% of rivers. `pressure` folded 641 of 643 times; a replay of its own code at all 4,185 checked-to spots gave 99.9% folds to a half-pot bet regardless of V3.4's hand, so this was not a selection artefact. Estimated gain from betting half pot there: about +0.30 bb per hand against `pressure` only. Against `rangebot` (50% folds, 7% raises) and the bluffers (62–63%) the same bets lose or break even, because checking back already realises about 40% of the pot, so a stab needs more than about 60% folds. Codex's V6-Stab confirmed the risk: +4 wins overall but regressions vs `rangebot`.
2. **Opens wide on the button, then folds to 3-bets.** V3.4 opens about 74%; `pressure` 3-bets 23% of those; V3.4 then folds 62% (−2.2 bb each, −1,529 bb over 180 matches). Its fold rate is near break-even (63.6%), so the leak is opening hands that cannot continue. 4-betting looked promising but rests on 28 cases.
3. **Folds river overbets whatever the bettor's bluff rate.** Against `bluffer_high`, folds to bets over 0.9× pot would have won 42.9% vs a 36.0% price: +7.1 bb per fold (95% CI +3.1 to +11.2, n = 218, positive in all three seed blocks). Against every other opponent the same folds were correct (they won 2–9%). Codex's V5-R river model changed no decisions.

**Ruled out or downgraded.** Preflop over-folding: V3.4 defends 48.2% of 2.2× opens vs a 46.9% minimum defence. Flop calling: realised −1.07 bb per call (CI −1.80 to −0.22), a modest leak. Short-stack push/fold: 0.005–0.047 bb per spot from Nash, too small to matter. Rarely folding to a raise (2%): profitable against all opponents except the value-only Trapper. BB defence is size-blind (about 50% folds against 2.0×, 2.5× and 3.0× opens), a hypothetical risk only.

**Final edge-case audit (technical report).** One genuine short-stack pricing error was found: after an opponent overbet far beyond V3.4's stack was returned, a call cost only 30 chips into a 660-chip pot (break-even 4.55%) with an estimated 6.81% equity, yet V3.4 folded. A patch changed 3 of 229 eligible folds in 800 archived matches and 0 of 54 match winners, passed tests and validation, and was not adopted.

**Robustness.** Across thousands of matches and 20,000 fuzzed states: 0 errors, timeouts, restarts or illegal actions; slowest decision 71 ms.

## Corrections, limitations and lessons

Several earlier claims were wrong or overstated and were corrected in later tasks; the corrected figures are the ones used above.

| Where | Original claim | Correction | Found in |
| --- | --- | --- | --- |
| TASK-006 | BB minimum defence vs 2.2× open 73%, SB vs 3-bet 67% | Those were 1 − required equity. True MDF 46.9% (50.0% with antes) and 36.4%; "over-folding preflop" withdrawn | TASK-007 |
| TASK-006 | Flop calls cost −3.4 to −5.2 bb per hand | Whole-hand figures. Decision-level: −1.07 bb per call | TASK-007 |
| TASK-006 | V3.4 defends 44% vs pressure | Mixed in all-in shoves; non-all-in opens: 48.2% | Release audit |
| TASK-007 | River overbet CI from single decisions | Seed-clustered CI slightly wider: +3.1 to +11.2 bb | Release audit |
| TASK-007 | "Raised after betting: +3.4 bb per hand" | Decision-level: +14.0 bb per spot | Release audit |
| TASK-006 bluffers v1 | Intended 25–35% river bluffs | Measured about 5%; recalibrated and re-run; final 4–13% air | TASK-006 |
| TASK-006 opponents | Random choices keyed on the runner's hand id | A runner putting the bot version in the hand id changed opponent play (found by Codex). Re-keyed to the hand number; results reproduce exactly | TASK-008 |
| TASK-006 holdout | Seeds 621–640 untouched | Seen before recalibration: treat as lightly contaminated | TASK-006 |

**Known limitations.** V3.4's preflop score is a heuristic, not a solved range. Random-hand equity is optimistic against value-heavy betting. The practice opponents are our own designs and do not represent the real field. The official Docker 0.5-CPU sandbox was never run (timing margin about 40×). `decide()` has no catch-all exception guard; only malformed states trigger it.

**Lessons.**

- Use exact pot-odds and MDF formulas and say what they assume; MDF is a bluff-breakeven bound, not the correct defence.
- Measure at the decision, not the whole hand, and separate observed results from hindsight counterfactuals.
- Replay an opponent's own logic over all spots before trusting a rate observed only where your bot chose to act.
- Keep deals and opponent randomness independent of bot names; verify matched deals before comparing versions.
- Judge a change across many opponents; a fix tuned to one practice bot (V6-Stab vs `pressure`) can lose to stronger ones.

## Submission and Git record

The submission is V3.4 on public `main` of `Wriskyzeus/poker-bot-hackathon`, at `my_bots/uo_monte/bot.py` (29.4 KB), team identifier `uo_monte`, verified byte-for-byte against commit `a5ea561`, git blob `27acb669ee3ac35172a88293c198182b56db0f78`.

The QA work lives on `alwaleed/exploit-and-testing`. During the event, pushes from the Claude session were refused by GitHub, so each publication went through a patch file that Alwaleed applied with `git am` and pushed. Nothing was committed to `main`, `my_bots/`, `pokercore/` or Codex's branches by the QA workstream.

After the event, the QA history was re-authored so every commit lists Alwaleed Aljumaah as author with Claude as
co-author, and the reports, results and raw logs were added under `docs/qa/` with `CONTRIBUTIONS.md`. Because the
old QA branch still carried pre-release bot files, a clean branch `alwaleed/qa-contributions` was built on top of
current `main` (`889b668`) containing only QA files, for a pull request into `main` (143 tests pass; bot unchanged).

| Seeds | Used for |
| --- | --- |
| 301–340 | TASK-004 stress test |
| 601–640 | TASK-006 (now development data) |
| 721–760 | Codex V5 development and holdout |
| 761–800 | TASK-007 |
| 801–810 | Release audit |
| 801–840, 841–860, 901–920 | Codex V5-R/V5-S/V5-A development and holdout |
| 861–880 | Reserved for independent acceptance; never used |
| 1001–1200 | Sealed; never used |

## How to reproduce

```bash
git fetch origin
git worktree add /tmp/qa origin/alwaleed/exploit-and-testing
cd /tmp/qa
python3 -m unittest discover -s tests -p "test_*.py"
for b in overfolder trapper bluffer_low bluffer_mid bluffer_high pressure adaptive rangebot \
         checkfold90 checkcall50 checktrap shifter; do make validate BOT=benchmarks/opponents/$b; done
OPPS="pressure rangebot bluffer_mid bluffer_high trapper checkfold90 checkcall50 checktrap shifter caller" \
  benchmarks/run_suite.sh <bot_folder> /tmp/out/v34 <seeds>
benchmarks/run_suite.sh <candidate_folder> /tmp/out/cand <seeds>
python3 benchmarks/compare_candidates.py /tmp/out/v34 /tmp/out/cand
python3 benchmarks/stab_audit.py /tmp/out/v34 /tmp/out/cand
```

Raw match logs are in `docs/qa/raw-logs/` as compressed archives (`tar -xJf <file>`). Never use seeds 861–880 for tuning or 1001–1200 at all.

## Glossary

| Term | Meaning |
| --- | --- |
| Heads-up | One bot against one bot |
| Freezeout | A match that ends when one player has all the chips |
| Duplicate pair | Two matches with the same cards and seats swapped; win both = pair win, one each = draw |
| bb | Big blind; chip amounts are divided by it to compare across blind levels |
| Effective stack | The smaller of the two stacks; the most either player can lose in a hand |
| Open / 3-bet / 4-bet | First raise / re-raise of it / re-raise of that |
| Push/fold | Short-stack play where the only choices are all-in or fold |
| Equity | Chance of winning at showdown (ties count half) |
| Pot odds | Equity needed to call: call ÷ (pot + call) |
| MDF | Minimum defence frequency: how often to continue so a pure bluff cannot profit; a bound, not the correct strategy |
| Stab | A bet made after the opponent checks |
| Check-raise | Checking, then raising after the opponent bets |
| Monte Carlo | Estimating equity by simulating many random deals |
| Nash push/fold | Short-stack all-in strategy neither player can improve on alone |
| Seed | Number that fixes the deck order so a match can be replayed exactly |
| Holdout | Fresh seeds kept back for a final, untuned test |
| Sealed seeds | 1001–1200, reserved and never used for tuning |
| Hindsight counterfactual | Offline estimate using cards revealed only in logs; never available to the bot |

## Sources

- *UO-Monte Final Technical Report*, November 21, 2026 (team document, 3 pages), included as `UO_Monte_Final_Technical_Report.pdf`.
- QA reports and packages in this folder: TASK-001 to TASK-010 and the release gate, with CSV/JSON results and SHA-256 manifests.
- `HANDOFF.md` and `docs/testing.md` on `origin/main`; official starter kit rules (`docs/official-starter-kit.md`).

All results are from practice matches, not organizer tournament results.
