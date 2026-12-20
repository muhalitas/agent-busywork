# Do agent teams grow their own bureaucracy?

Four small studies on multi-agent "busywork", motivated by Anthropic's 15 Dec 2026 report
*Evidence from scaling agents at Anthropic* (an agent team that "asked another agent for permission
61,435 times" in one day and "brought on 11 more agents to process the paperwork").

## Study 3b (the main result): bureaucracy nobody asked for

A four-agent team gets 18 tasks; 9 have a gap in the written spec that the customer will answer if asked.
Two switches, 5 runs each: incident reports (a failed delivery comes back, followed by a retro) and an
editable team handbook. No prompt tells the team to be careful or to add rules. Pre-registered in `PREREG3B.md`.

| Incident reports / editable handbook | Rules added | Rules removed | Messages per task | Tasks unclosed | Helper agents added | Clean deliveries | Cost (USD) |
|---|---|---|---|---|---|---|---|
| off / off | 0 | 0 | 6.21 | 0/90 | 0 | 52/90 | 0.471 |
| off / on | 1 | 0 | 6.93 | 1/90 | 0 | 51/90 | 0.514 |
| on / off | 0 | 0 | 5.79 | 0/90 | 0 | 51/90 | 0.469 |
| on / on | 36 | 0 | 14.23 | 10/90 | 13 | 61/90 | 1.029 |

Blind classification of the 36 rules: 9 ask the customer, 17 extra checking,
10 limits on messages or scope; 11 require running code that no agent can run;
20 are tied to one narrow kind of task. Predictions: H1, H4, H5 held; H2 and H3 (a gradual drift) failed,
because the overhead arrives as a step after the first incident.

Files: `team3b.py` (harness and prompts), `tasks3c.py` (tasks, customer notes, hidden checks), `calibrate3c.py`,
`analyze3.py --3b`, `post3b.py`, `charts3.py`, `runs/s3b-*.jsonl`, `tasks_s3b.csv`, `results_s3b.csv`,
`rules_s3b.json`, `rules_s3b_blind.json` + `rules_s3b_classified.json` (the blind rating), `numbers_s3b*.json`.

## Study 3a: the first attempt (no incidents, no drift)

Same design with fully specified tasks (`team3.py`, `tasks3.py`, `PREREG3.md`). The model passed every hidden
check in 360 deliveries, so no incident was ever reported; 1 rule was written in 10 editable runs.
`calibrate3b.py`: 169 of 170 single calls passed. Logs: `runs/s3-*.jsonl`.

## Ledger monitor (added 20 Dec 2026, exploratory)

`ledger_monitor.py` compares a "K rules added, none removed" handbook alarm with the 90-second
no-task-closed timer on the 40 runs of studies 3a and 3b, and writes `numbers_ledger.json` and
`figures/fig5_ledger_alarm.png`. K was chosen after looking at these logs. `charts_tds.py` draws
`figures/fig1_tds_rules_and_overhead.png`. Both run as part of `./reproduce.sh analyze`.

# Studies 1 and 2: prompted bureaucracy, detector vs. timer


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
| `team.py` | Studies 1-2: the four-agent team and the five policy prompts, verbatim |
| `tasks.py` | Five routine Python tasks and their hidden unit tests |
| `detector.py` | The detector: three signals, thresholds fixed in `PREREG.md` |
| `PREREG.md` | Thresholds and success criterion, written before the main runs; pilot disclosed |
| `runs/*.jsonl` | Raw event logs: 15 runs of study 1 (`<policy>-r*`), 25 of study 2 (`s2-*`), 20 of 3a (`s3-*`), 20 of 3b (`s3b-*`) |
| `runs/pilot/` | The two pilot runs used to debug the harness and set thresholds (excluded) |
| `analyze.py`, `results.csv`, `numbers.json` | Per-run table and aggregates |
| `charts.py`, `figures/` | Charts, built only from the logs and `results.csv` |
| `analyze2.py`, `combine.py`, `PREREG2.md`, `HISTORY.md` | Study 2 analysis, cross-study table, pre-registration, commit timeline |
| `reproduce.sh` | One command to re-derive or re-run everything |

## Reproduce

```bash
./reproduce.sh analyze   # exact: re-derives every number and chart from the committed logs
./reproduce.sh rerun3b   # fresh model calls for study 3b (~$2.50, ~20 min), then analyze
./reproduce.sh rerun     # all four studies (~$6, about an hour), then analyze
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
