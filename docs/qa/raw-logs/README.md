# Raw match logs

Full JSONL event logs from the official runner (`play.py`), one archive per task. Each log records every hand's
deal, every decision with the public game state, and the result. Opponent hole cards in these logs come from the
runner after the match and were used only for offline analysis; no bot ever saw them.

| Archive | Matches | Seeds |
| --- | --- | --- |
| `task-004-logs.tar.xz` | 480 | 301–340 |
| `task-006-logs.tar.xz` | 1,200 | 601–640 (final, recalibrated opponents) |
| `task-006-v1-uncalibrated-logs.tar.xz` | 1,200 | 601–640 (first version, superseded) |
| `task-007-logs.tar.xz` | 640 | 761–800 |
| `release-gate-logs.tar.xz` | 180 | 801–810 |
| `task-010-smoke-logs.tar.xz` | 24 | 801–803 |

Extract with `tar -xJf <archive>`; the folder names match `docs/qa/task-*/results/`.
