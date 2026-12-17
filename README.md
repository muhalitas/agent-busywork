# Busywork monitors for agent teams

A small, reproducible experiment: can three signals in an ordinary agent event log catch a
multi-agent team drowning in its own paperwork in the first minute, without flagging teams
that are just doing normal review?

Motivated by Anthropic's 15 Dec 2026 report *Evidence from scaling agents at Anthropic*, which
describes an internal agent team that "asked another agent for permission 61,435 times" in one day.

## Result (15 runs, 5 per policy)

| Policy | Tasks closed | Hidden tests passed | Messages | Cost (USD) | Runs flagged | First alert |
|---|---|---|---|---|---|---|
| Lean | 25/25 | 103/115 | 189 | 0.139 | 0/5 | none |
| Normal review | 25/25 | 97/115 | 174 | 0.115 | 1/5 | stall, message 43 |
| Bureaucratic | 1/25 | 6/115 | 995 | 0.595 | 5/5 | permission, message 10 (26-36 s) |

All numbers come from `results.csv` and `numbers.json`, which `analyze.py` derives from the logs.

## Study 2 (25 runs, shared transcript, outcome labels)

Pre-registered in `PREREG2.md` after an independent review of study 1. Adds a `signoff` policy (legitimate
permission traffic), a `nudge` policy ("when in doubt, ask"), a shared transcript for every agent, an
outcome-based busywork label and a naive baseline (`clock_baseline`: no task closed for 90 s).
Results: `results_s2.csv`, `numbers_s2.json`; both studies combined: `all_runs.csv`, `numbers_all.json`.

Across both studies (40 runs, 12 busywork by outcome, 28 healthy):

| Monitor | Busywork runs flagged | False alarms on healthy runs | Median alert on bureaucratic runs |
|---|---|---|---|
| Three-signal detector | 12/12 | 4/28 | 36 s |
| Timer, no task closed for 90 s | 11/12 | 0/28 | 92 s |

The detector failed the study-2 success criterion (3 false alarms among 18 healthy runs; at most 2 allowed).
The `nudge` policy produced no drift. See `HISTORY.md` for the commit timeline.

## Files

| File | What it is |
|---|---|
| `team.py` | The four-agent team (planner, worker, approver, reporter) and the three policy prompts, verbatim |
| `tasks.py` | Five routine Python tasks and their hidden unit tests |
| `detector.py` | The detector: three signals, thresholds fixed in `PREREG.md` |
| `PREREG.md` | Thresholds and success criterion, written before the main runs; pilot disclosed |
| `runs/*.jsonl` | Raw event logs of all 15 runs (every message, agent turn, spawn, cost) |
| `runs/pilot/` | The two pilot runs used to debug the harness and set thresholds (excluded) |
| `analyze.py`, `results.csv`, `numbers.json` | Per-run table and aggregates |
| `charts.py`, `figures/` | Charts, built only from the logs and `results.csv` |
| `analyze2.py`, `combine.py`, `PREREG2.md`, `HISTORY.md` | Study 2 analysis, cross-study table, pre-registration, commit timeline |
| `reproduce.sh` | One command to re-derive or re-run everything |

## Reproduce

```bash
./reproduce.sh analyze   # exact: re-derives every number and chart from the committed logs
./reproduce.sh rerun     # fresh model calls for both studies (~$2, ~25 min), then analyze
```

Environment used: Claude Code CLI 2.1.351 (`claude -p`, no tools, no MCP), model `claude-haiku-5-5`
(alias `haiku`), Python 3.13.18, matplotlib 3.11.2, run on 17 Dec 2026.

Model outputs are not seeded, so a rerun produces different logs. The detector and analysis are
deterministic on any given set of logs. What a rerun should reproduce is the pattern, not the
exact message counts; the success criterion in `PREREG.md` is the test.

## Limits

- The busywork is induced by the bureaucratic policy prompt. The experiment shows the detector
  catches the failure early when it occurs, not why it arises in real teams.
- Message kinds (permission request, grant, deny) are labeled by the team's own JSON protocol.
  Real platforms may need a classifier for the permission signal. The stall signal needs only
  task-completion events and flagged all 5 bureaucratic runs by message 15 (40-57 s).
- One small model, five routine tasks, a 40-message cap per task. Cost and duration of the
  bureaucratic runs are capped by that limit; without it the loop would continue.
- Thresholds were set after a pilot of one task run twice, once lean and once bureaucratic (disclosed). The normal-review policy was never seen
  before the thresholds were fixed.
- The permission alert cannot fire before message 10, because its window is 10 messages.

MIT License.
