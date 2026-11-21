# TASK-CLAUDE-009 Phase A — why V3.4 loses to `pressure` (existing logs only)

Data: committed V3.4 (`a5ea561`, main blob `27acb669…`) vs `pressure`, standard blinds, 180 matches / 14,899 hands from TASK-006 (601–640), TASK-007 (761–800) and the release gate (801–810). No new matches; seeds 861–880 untouched. V3.4 total: **−2,415 bb (−0.162 bb/hand)**, pairs 10 W / 45 D / 35 L.
Benchmark source check: `alwaleed/exploit-and-testing@6b2e7d5` has the same file tree as my tested copy; 123 tests pass; all 8 opponents pass the official validator; hero-renaming test gives identical results.
Evidence labels: **OBSERVED** = public actions and realised chips. **ESTIMATE** = counterfactual built from observed public response rates (no hidden cards). `pressure` is my own toy; items marked *toy-specific* rely on its simplifications.

## Where the chips go (OBSERVED)
| Position, effective stack | Hands | bb/hand | Chips |
|---|---|---|---|
| BB, 15–30 bb | 1,104 | −0.60 | −192,765 |
| SB, 30–60 bb | 1,881 | −0.41 | −128,780 |
| BB, 30–60 bb | 1,852 | −0.34 | −108,142 |
| BB, >60 bb | 3,559 | −0.21 | −82,181 |
| BB, ≤15 bb | 936 | −0.17 | −81,900 |
| SB, 15–30 bb | 1,063 | −0.19 | −41,287 |
| SB, >60 bb | 3,559 | +0.18 | +74,781 |
| SB, ≤15 bb | 945 | +0.13 | +60,274 |
The damage is in the middle of the match (15–60 bb), not deep-stacked and not in push/fold.

Largest preflop lines (H = V3.4, O = pressure): BB `O raises, H folds` 2,655× = −2,666 bb; SB `H opens, O 3-bets, H folds` 694× = −1,529 bb; BB `O raises, H calls` 2,110× = −1,040 bb; SB `H folds` 1,921× = −978 bb. Wins: SB `H opens, O folds` +2,160 bb; BB walks +937 bb.

## Ranked weaknesses
### 1. V3.4 rarely bets when the opponent checks to it (largest measured; opponent-specific)
* OBSERVED: after `pressure` checks, V3.4 bets only 22% (flop), 14% (turn), 5% (river). When it did bet, pressure folded **641 of 643 times (99.7%)**.
* ESTIMATE: in 1,539 hands V3.4 checked back its first such chance (average pot 6.4 bb; it then realised +3.45 bb). Betting half pot instead, at the observed fold rate and assuming the bet is fully lost when called, gains **+2.89 bb per spot = +4,444 bb (95% CI +3,793 to +5,043), +0.30 bb per hand played**, more than the whole −0.16 deficit.
* It does NOT generalise: same estimate vs rangebot −0.16 bb/hand (it folds 51%), bluffer_mid −0.12 (52%), bluffer_high −0.10 (54%), trapper +0.12 (92.5%). *Toy-specific*: pressure folds every unpaired hand after checking.
* Recommendation: an opponent-conditional stab. Count, from public actions only, how often this opponent folds to V3.4's bet after checking; start from a ~50% prior and bet more only when the observed rate is clearly high (for example ≥75% with ≥6 samples); stop when it drops. Caveat: only ~3.6 such observations per match today, so learning is slow unless the prior allows a few probing bets.
* Regression test: paired suite must improve vs pressure and trapper and must not lose vs rangebot, bluffer_mid, bluffer_high.

### 2. Opening wide from the SB, then folding to 3-bets (clear cost; fix is partly risk-free)
* OBSERVED (≥20 bb): V3.4 opens ~74% of buttons; pressure 3-bets 23% (to 3.0× the open); V3.4 then folds 62%, calls 35%, 4-bets 3%. `open → 3-bet → fold` costs 2.2 bb each, −1,529 bb in total. Calling the 3-bet averaged −1.20 bb/hand (different hands, not a like-for-like EV).
* Price: the 3-bettor risks 5.6 to win 3.2 → needs 63.6% folds; V3.4 folds 62%, so its fold rate is about at break-even. The leak is not "folds too often" but that many opened hands cannot continue.
* 4-bet evidence (thin): pressure folded 19 of 28 (68%) of V3.4's 4-bets/jams; a 4-bet to ~15 bb risks ~13.0 to win 8.8 → needs ~60%. n=28 (rough 95% range 49–83%), V3.4's 4-bets were its strongest hands, and pressure jammed back 5 of 28 (18%). Suggestive only. *Toy-specific*: pressure folds all but its top ~7% to a 4-bet.
* Recommendation, in order of safety: (a) vs an opponent whose observed 3-bet rate is high (≥20% over ≥15 opens), stop opening the weakest hands that always fold to a 3-bet (no added risk); (b) call 3-bets a little wider in position with suited/connected hands; (c) only then a small number of blocker 4-bets, capped so a 4-bet never commits more than a planned share of the stack below ~40 bb, where a jam back is most costly.

### 3. Big blind versus opens: passive, but "3-bet more" is NOT supported as a bluff
* OBSERVED: vs 2.2× opens (n=4,812) V3.4 folds 52%, calls 42%, 3-bets 6%. Folding costs 1 bb each (−2,666 bb), but a 48% defence is at the exact MDF (46.9%), so folding frequency alone is not the error.
* OBSERVED reply to V3.4's 3-bets (n=301): pressure folds 48%, calls 38%, 4-bets 14%. A pure bluff 3-bet to 6.6 bb needs 63.6% folds; at 48% it loses about 0.48×3.2 − 0.52×5.6 = **−1.4 bb before any equity**, and 14% of the time it faces a 4-bet. V3.4's own 3-bets averaged +3.16 bb/hand, but those were its best ~6% of hands.
* Size-awareness (from rangebot logs, TASK-008 audit): V3.4 folds ~50% whether the open is 2.0×, 2.5× or 3.0× (defends 54% vs 3.0× where MDF is 37.5%). Hypothetical risk against opponents who size up with value; no measured loss.
* Recommendation: modestly widen value 3-bets (hands that are ahead of an 80% opening range and happy to play a bigger pot); do not add bluff 3-bets vs this profile; make calling thresholds depend on the price actually offered. Much of the BB loss is better attacked through item 1 (pots V3.4 already enters and then checks away).

## What is not shown
No hidden-card hindsight was used. Items 1–2 are counterfactual estimates against one deterministic toy opponent; a real opponent may check strong hands or 4-bet/jam wider. Nothing here proves a tournament gain. Short-stack calling (TASK-006: ~50 bb over 80 matches) is minor.

## Phase B
NOT RUN: no frozen V5-S / V5-A candidate has been shared. Seeds 861–880 remain unused. Until a candidate passes that check, the recommendation stays: **keep V3.4 (release GO from the gate audit; main bot blob unchanged at `27acb669…`)**.

Files: `pressure_diag.py`, `stab.py`, `diag_pressure.txt`, `stab.txt` (sandbox /tmp/t009). No commits, pushes or edits to tracked files in this phase.
