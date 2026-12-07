# Contributions

Team UO-Monte, IEEE uOttawa × LARUS Poker Bot Hackathon (November 21, 2026).

| Contributor | Role | Where to find the work |
|---|---|---|
| Toufic Haddad, with OpenAI Codex | Tournament bot strategy and integration (V3.2 → V3.4 release, V3.5–V6 experiments), release to `main` | `my_bots/uo_monte/`, branch `feature/strategy` |
| Alwaleed Aljumaah, with Claude (Anthropic) | Independent QA and testing: paired-seat benchmark harness, thirteen original practice opponents, statistical audits of strategy changes, licensing research, release-gate verification, opponent handoff tooling | `benchmarks/`, `tests/` (harness and opponent tests), `docs/qa/`, branch `alwaleed/exploit-and-testing` |
| ChatGPT | Task coordination and review through `HANDOFF.md` | `HANDOFF.md`, `docs/testing.md` |

## How the QA work was done
Alwaleed set and approved each task, reviewed every result, relayed work between the agents, and approved every
commit. Claude wrote code, ran benchmarks and drafted reports under that direction; commits carry
`Co-Authored-By: Claude` trailers. The two humans made every release decision.

Task-by-task reports, results and checksums: [`docs/qa/README.md`](docs/qa/README.md).
