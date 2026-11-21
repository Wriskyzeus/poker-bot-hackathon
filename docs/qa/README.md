# UO-Monte independent QA record

This folder is the evidence for the independent quality-assurance and testing workstream of team UO-Monte
(IEEE uOttawa × LARUS Poker Bot Hackathon, November 21, 2026). The work was directed, reviewed and approved
by **Alwaleed Aljumaah**, with **Claude (Anthropic)** as the AI coding and analysis assistant. Every task was
assigned through `HANDOFF.md`, delivered as a report plus a reproducible package, and emailed to the team
during the event; this folder preserves those deliverables in the repository.

The tournament bot itself (`my_bots/uo_monte/bot.py`, released as V3.4) was owned by the other teammate and
Codex. Nothing in this workstream modified the bot, `pokercore/` or `main`.

Start with [`COMBINED-REPORT.md`](COMBINED-REPORT.md) for the whole story in one document, and
[`UO_Monte_Final_Technical_Report.pdf`](UO_Monte_Final_Technical_Report.pdf) for the team's final technical report.

## What each task did

| Folder | Task | Main result |
|---|---|---|
| `task-001/` | Read-only review of the bot and the team's benchmark claims | Showed the early version comparisons were within noise and the opponent statistics mixed different situations |
| `task-002-003/` | Paired-seat benchmark harness (`benchmarks/paired_eval.py`) and the first two practice opponents | Fair same-cards, swapped-seat comparisons with duplicate-pair scoring; example outputs here, code in `benchmarks/` |
| `task-004/` | Stress test of V3.4: 480 matches, seeds 301–340 | 202/240 vs Overfolder, 204/240 vs Trapper; three weakness hypotheses |
| `task-005/` | Licensing audit of open-source poker solvers; own push/fold Nash solver and 169×169 equity matrix | Chart swap NO-GO (V3.4 loses only 0.005–0.047 bb per short-stack spot); no third-party code used |
| `task-006/` | Five adversarial opponents (bluffers, pressure, adaptive): 1,200 matches, seeds 601–640 | V3.4 behind under standard blinds (dev 6/62/32 pairs, holdout 13/61/26) |
| `task-007/` | Audit of TASK-006 maths; independent `rangebot`; 640 matches, seeds 761–800 | Corrected two TASK-006 claims; results replicated on fresh seeds |
| `release-gate/` | Release audit of the submitted bot on `main` | GO: byte-identical to V3.4, validator passed, 180 matches and 20,000 fuzzed states with zero errors |
| `task-008/` | Handoff of the opponents to Codex; canonical hand ids | Opponent randomness made independent of bot names; portable suite and comparison tools |
| `task-009/` | Why V3.4 loses to the pressure opponent (existing logs only) | Ranked leaks: not betting when checked to, opening too wide then folding to 3-bets |
| `task-010/` | Is the checked-to signal real; regression opponents for it | Real for `pressure`, not for stronger opponents; four stab-testing opponents |

Corrections found in later tasks are recorded in the later reports (for example, TASK-007 corrects TASK-006's
minimum-defence figures).

## Notes on the evidence
- Results are CSV/JSON summaries (`matches.csv`, `pairs.csv`, `manifest.json`, `summary.txt`) with SHA-256
  manifests. The full per-hand event logs (about 1.3 GB) are in `raw-logs/` as xz-compressed tar archives
  (41 MB); extract one with `tar -xJf raw-logs/<file>`.
- Paths such as `/tmp/...` and `/home/claude/...` in command columns are from the sandbox where the work ran.
  Use `benchmarks/run_suite.sh` and `benchmarks/compare_candidates.py` for portable reruns.
- `original-package-SHA256SUMS.txt` lists checksums of each package as delivered (including code now kept in
  `benchmarks/` and `tests/`). `SHA256SUMS.txt` in this folder covers the files as stored here.
- All numbers come from practice matches against our own test opponents, not organizer tournament results.
