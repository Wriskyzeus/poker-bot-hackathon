# TASK-CLAUDE-001 report: independent opponent-model / benchmark QA audit

Read-only review. No code was changed, committed, pushed or merged. No bot code, tests or benchmarks were run. A read-only copy of the repo was cloned into Claude's own workspace, and one small arithmetic script was run on the benchmark counts reported in `docs/testing.md`.

## Two time-sensitive points
- **Release gap.** HANDOFF.md says the final validated strategy has not yet been promoted to `main`, and `main` is what gets submitted. If nothing is merged before the cutoff, the entry is the starter template.
- **Deadline.** AGENTS.md and HANDOFF.md give 6:30 PM Eastern, Nov 21, 2026. Plan to freeze well before that.

## 1. Files and commits reviewed
- `origin/main` at `f454b2b`: AGENTS.md, HANDOFF.md, docs/testing.md
- `origin/feature/strategy` at `cfab27c` (V3.2): `my_bots/uo_monte/bot.py` (496 lines)
- Not reviewed: V3.3 (local, uncommitted), any "V3.4" (not mentioned in committed files), the practice opponents, raw benchmark logs, `tests/test_uo_monte_bot.py`.

## 2. Top three findings

### Finding 1: the benchmarks cannot separate the versions, and nobody else can reproduce them
- 40 matches per opponent: a 31/40 result has a 95% range of about 62-88%. Aggressive 34 to 31 is p about 0.39, which is noise.
- V3.1 to V3.2 is quoted as 148 to 162 of 200, but Caller is 40/40 for every version. Without Caller it is 108 to 122 of 160, about +8.7 points, p about 0.08 (matches treated as independent). Suggestive, not proven.
- V3.3 vs V3.2 is 318 vs 316 of 400 (p about 0.86): indistinguishable. "Freeze candidate" is not supported by this test.
- Aggressive, Tight and Mixed were written by the same agent that tunes the bot and are not committed (docs say the local `benchmarks/` directory is untracked; the repo only has `bots/caller` and `bots/template`). The "unseen" seeds 21-40 reuse the same five opponents that shaped V3.1-V3.3: unseen seeds, not unseen opponents.
- The tournament scores a duplicate pair as win/draw/loss, but the benchmarks report single matches.

### Finding 2: the opponent statistics mix different situations
- `_opponent_history` (preflop) counts all opponent raise/call/fold events in the log window, mixing small-blind limps, big-blind defends and calls of our 3-bets. A normal big blind who defends by calling can be labelled a "caller" (>55%).
- Its direction looks inverted (hypothesis to test): against a frequent raiser (adjustment -3) the bot opens wider (cutoff 40 vs 43) but 3-bets only at 80 (vs 77) and calls at 53 (vs 50), so it defends tighter against the opponents who most deserve a wide defence.
- `_river_aggression` pools each opponent's first action per (hand, street). That mixes "bets when checked to" with "raises over our bet" and folds. Heads-up positions flip every hand, so in-position and out-of-position play are blended. It is named "river" but also feeds the flop/turn `_stack_commitment`.
- `match_action_log` keeps only the last 200 entries. Roughly 15-25 hands (estimate, not measured), so these are recent-hands stats and the 25% starting prior dominates the river numbers.

### Finding 3: no way to exploit players who fold too much
- The code assumes no fold equity; the free-check branch only bets at 72% equity or more. The only available exploit is to get tighter against aggression.
- No documented practice opponent folds too often, so it could not be measured even if it existed.
- The judged "best exploitative strategy" prize and the measured "biggest bluffer" prize (bets with under 40% equity that win by folds) cannot be won with the current logic.

### Also noticed
- Short-stack push/fold (8 big blinds or fewer), antes (level 6+) and rising blinds against Floorfix are essentially untested in the benchmarks. Official half-CPU sandbox timing is unverified (local max 31 ms vs 2,000 ms limit).

## 3. Proposed interfaces (not implemented)

```python
def _opponent_stats(state: dict) -> dict:
    """Pure function of match_action_log + action_log. No side effects."""
    # {"hands": int, "window_full": bool,
    #  "preflop": {"sb_open_raise": S, "sb_open_limp": S, "bb_fold_vs_raise": S, "bb_3bet": S},
    #  "flop"|"turn"|"river": {"bet_when_checked_to": S, "fold_to_bet": S, "raise_vs_bet": S}}
    # S = {"k": successes, "n": opportunities, "rate": shrunk estimate, "lo": .., "hi": ..}

def _exploit_adjustment(stats: dict, spot: str) -> dict:
    """Returns {} unless n is large enough (e.g. >= 15 opportunities). Optional, additive."""
```

- **Denominators:** count only decisions where the opponent faced that situation. `fold_to_bet` counts only times they faced our bet; `bet_when_checked_to` only times they could check. Skip actions after an all-in.
- **Sparse data:** shrink toward a prior, `(k+a)/(n+a+b)`, and cap how far any adjustment can move.
- **Showdowns:** `show` entries are legal public information but biased (called hands only). If a small cache stores each hand's board as it is played, later showdowns can be classified as value or bluff. Weak evidence only.

Interactions with existing code:
- Keep `_river_aggression` unchanged until parity tests pass. Feeding tracker rates into the same `aggression` variable would double-adjust.
- Pin a regression test: with the tracker off, V3.2 returns identical actions on a few hundred recorded states.
- Stay deterministic: no clock or randomness. Any cache must reset when `hand_num` goes backward (a harness running several matches in one process would otherwise leak state).
- `estimate_equity` stays as is (random-hand equity). Timing cost is negligible.

## 4. Test and benchmark plan
- **Sealed seeds:** 1001-1200 (200 seeds x both seats = 400 matches per opponent). Run only for release candidates, at most three times, so they do not become tuning data. Matches take about 1 s locally, so roughly 5-10 minutes per opponent.
- **Why 400:** detecting 65% to 75% needs about 330 matches per version; 70% to 75% needs over 1,000. Smaller runs cannot resolve small changes.
- **Report:** pair-level win/draw/loss (the qualification metric); match win rate with Wilson 95% intervals; Caller excluded from totals; flat-blind rows kept separate.
- **Regimes:** use `play.py` `--blinds turbo` and a small `--stack` to exercise push/fold and antes; use `--docker` for sandbox timing if Docker works.
- **Opponents:** at least three new ones not designed from the leak analysis.
- **Promotion rule, agreed beforehand:** a new version must show no CI-confirmed regression against any opponent on the sealed set.
- **Logging:** exit reason, exceptions, timeouts, p50/p95/p99/max decision time by street.

## 5. Three independent tasks for Claude after approval (outside `my_bots/uo_monte`)
1. **Holdout harness** (about 60-75 min): runs the plan above and outputs the table; commits the practice opponents to a shared folder so everyone can reproduce results.
2. **New diverse opponents** (about 60 min): over-folder, limp/over-defender, check-raise trapper, an opponent that adapts to our bet frequency, and a short-stack shover. Each checked with `make validate`.
3. **Tracker prototype** (about 60-90 min): `_opponent_stats` as a standalone, unit-tested module with hand-checked counts and a replay test; not wired into `bot.py`. Alternative: a script comparing `_hand_features` ordering with exact heads-up equities.

## 6. Questions needing human or coordinator approval
1. Promote a known-good bot to `main` now as a safety net? V3.2 (`cfab27c`, 29 tests, validator passed) is the verified candidate. Who approves, and by what time?
2. Is "V3.4" real and committed? The docs only mention uncommitted V3.3.
3. May Claude write files on `alwaleed/exploit-and-testing` for tasks 1-3, and may the opponents and harness be committed to a shared folder?
4. Pursue the "best exploitative" and "biggest bluffer" prizes? That needs a fold-equity design decision from Codex.
5. Is Docker available on either laptop for the half-CPU timing check?
