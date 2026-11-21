# UO-Monte release gate and QA audit (Fable, Nov 21 2026, ~5:00 PM ET)

## 1. Verdict: GO — ship V3.4 as it stands on public main
| Check | Result |
|---|---|
| origin/main commit | 21a77691aaa94d2b87b7aab36517ae8fe78bda2b |
| main bot.py vs V3.4 (a5ea561) | identical: git blob 27acb669ee3ac35172a88293c198182b56db0f78, sha256 e887f6a3... |
| Official validator (clean export of main) | PASSED, 4/4 (validate_main.txt) |
| Imports | bisect, itertools, random, eval7 only |
| Forbidden behaviour | none found: no open/eval/exec/subprocess/socket/thread/os/sys; "hole_cards" is only the name of its own cards |
| Submission folder | only bot.py, 29,397 bytes; no data files |
| 180 matches, fresh seeds 801-810 (standard x6 opponents; turbo and 100/200/20@2000 x3) | 0 errors, 0 timeouts, 0 restarts; 21,284 decisions, 0 corrected by the engine; max 45 ms |
| 20,000 randomized extreme states through decide() | 0 exceptions, 0 illegal actions, 0 check-while-owing, 0 fold-when-free; worst 71 ms |

Not verified: official Docker sandbox at 0.5 CPU (timing margin is about 40x, so low risk). decide() has no catch-all try/except: a malformed state (for example an empty dict) raises and that hand would be folded; no realistic state triggered it.

Human checklist: (1) freeze main at 21a7769 unless both teammates approve a change, and redo these checks if it changes; (2) submit the organizer form with folder name uo_monte and keep the confirmation; (3) re-check the main SHA after submitting.

Results on 801-810 (V3.4 pairs W/D/L, standard): caller 10/0/0, trapper 8/2/0, overfolder 6/4/0, rangebot 2/7/1, bluffer_high 2/6/2, pressure 3/4/3.

## 2. Audit of earlier findings (TASK-006/007)
**MDF / pot odds (TASK-007 section 1a): correct.** Re-derived by hand: BB vs 2.2bb open, opener risks 1.7 to win 1.5 -> break-even fold 53.1%, MDF 46.9% (50.0% with 0.1bb antes); call 1.2 into 3.2 -> 27.3% equity. SB vs 3-bet to 6.6: 3-bettor risks 5.6 to win 3.2 -> 63.6%, MDF 36.4%; call needs 33.3%.

**Correction to a denominator:** the "V3.4 defends 44% vs pressure" figure mixed in all-in shoves. Restricting to non-all-in opens with >=20bb effective (n=4,725): fold 51.8%, call 42.0%, re-raise 6.2% -> defends 48.2% vs MDF 46.9%. SB facing 3x 3-bets: defends 38-40% vs MDF 36.4%. Conclusion unchanged and firmer: V3.4 is NOT over-folding preflop.

**Claim 1, river overbets: HOLDS, but narrowly.** Pooled over three seed blocks, V3.4's folds to >0.9-pot river bets from bluffer_high would have won 42.9% vs a 36.0% price: +7.09 bb per fold, 95% CI [+3.1, +11.2] with a seed-clustered bootstrap (n=218; each block positive: +8.6, +6.6, +4.6). The earlier CI resampled single decisions and was slightly too narrow. Against every other opponent the same folds are right (win 3-9%). Caveats: bluffer_high was built to overbet-bluff, so this shows V3.4 does not adapt, not that real opponents do this; it is one cell picked out of about 30.

**Claim 2, loses to pressure: HOLDS as a result, cause unproven.** Pooled pairs 10 W / 45 D / 35 L (sign test p = 0.0003). On 801-810 alone it was even (3/4/3), so the size of the gap is uncertain. The "preflop pots -831 bb" number is arithmetically right but partly mechanical (pressure opens ~80% of hands). "Too passive preflop" (6% re-raise, 3% 4-bet) remains a hypothesis.

**Claim 3, almost never folds to a raise: frequency HOLDS, harm NOT shown.** 9 folds in 456 spots (2%). Measured at the decision, continuing earned +14.0 bb per spot on average (CI [+8.9, +19.0]); the earlier "+3.4 bb/hand" was a whole-hand figure. Only against the value-only trapper is it negative (-20.7 bb, n=6, plus TASK-004). Treat as a hypothetical risk.

**New observation:** V3.4's BB fold rate is about 50% whatever the open size (2.0x: defends 48.3% vs MDF 50.0%; 3.0x: 54.1% vs 37.5%). It is size-blind, so it over-defends big opens. Hypothetical risk only.

**Opponent legality:** rangebot, pressure, bluffers, adaptive, trapper, overfolder read only seat, stack, bet_this_street and bot_id from the players list; none reads hole_cards. All ran 0-error in the matches above.

## 3. Risks, ranked
1. (Process) main changing after this check, or the form not being submitted.
2. (Low) untested Docker 0.5-CPU sandbox.
3. (Strategy, known) loses to sustained preflop pressure; no validated fix exists.
4. (Strategy, narrow) river overbet folds vs frequent overbet-bluffers.
5. (Robustness, low) no catch-all exception guard in decide().

## 4. V5
Not evaluated: no frozen candidate was shared. Seeds 801-810 are now used for this gate; use 811-850 for a V5 acceptance run. With no tested V5, keep V3.4.

## 5. Commands
git fetch origin; git rev-parse origin/main:my_bots/uo_monte/bot.py; git archive origin/main | tar -x -C /tmp/gate/main; make validate BOT=my_bots/uo_monte; /tmp/gate/run_gate.sh (benchmarks/paired_eval.py, seeds 801-810 / 801-805); /tmp/gate/edge.py; /tmp/gate/partb.py.

## 6. git status --short (sandbox, branch alwaleed/exploit-and-testing, local HEAD 8f7e61a unpushed)
?? benchmarks/opponents/rangebot/
?? tests/test_rangebot.py
Nothing committed, pushed, merged or edited in tracked files during this audit.
