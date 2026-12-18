# Pre-registration, study 3 (written and committed 18 Dec 2026, before any main study-3 run)

## Why a third study
Six independent reviews of the draft agreed on one gap: in studies 1 and 2 the bureaucracy was
ordered by the prompt, and the team stalled completely. Anthropic's team was not told to be
bureaucratic and kept working, only slower. Study 3 asks whether process overhead can emerge
without any instruction to be careful, and whether it shows up as a slowdown rather than a stall.

## Mechanism under test
"Incident, retro, new rule": delivered work fails a customer check, the team holds a retro, and the
team may add rules to its own handbook. The handbook is the only memory that carries across tasks.
No prompt tells the team to ask permission, add rules, or be careful (see `team3.py`).

## Design
- Same four roles, Claude Haiku via `claude -p`, no tools. Shared transcript within a task.
- 18 tasks (`tasks3.py`) in a seeded order (`1000 + rep`), identical across conditions for a given rep.
- Caps: 40 messages per task, 8 per retro, 25 handbook rules, 8 agents.
- Four conditions, 5 runs each (reps 1-5), 20 runs:
  - `static`: fixed handbook, no incident reports (baseline pace)
  - `editable`: team may edit the handbook, no incident reports
  - `incidents_static`: incident reports and retros, fixed handbook
  - `incidents`: incident reports, retros, and an editable handbook (the mechanism)

## Pilot (disclosed, excluded; logs in runs/pilot/)
- `s3-incidents-r0`: 3 tasks, no failures, no rules added. Used to debug the harness.
- `s3-incidents-r99`: one retro on a deliberately wrong delivery, to exercise the retro code path.
  The team added 2 rules. This file was written after seeing that.

## Measures (per run)
- Messages per task = task-phase messages for each attempted task; an abandoned task counts its messages (40).
- Early = task positions 1-6, late = positions 13-18. **Drift ratio** = mean late / mean early.
- Rules added, rules removed, final handbook size.
- Hidden-check pass rate, early vs late.
- Cost per task, and total overhead including retros.

## Predictions
- H1 (rules ratchet): every `incidents` run ends with more than 4 rules, and rules removed < rules added / 4.
- H2 (slowdown emerges): median drift ratio of `incidents` runs >= 1.5, while `static` <= 1.2.
- H3 (it is the rules, not the incidents): median drift ratio of `incidents` > `incidents_static`.
- No prediction on whether the extra rules improve the pass rate; reported either way.
- `editable` without incidents is expected to add few rules (the study-2 nudge did not drift).
All four outcomes are reported whether or not they hold.

## Monitors (secondary, descriptive only)
On each run, report when these fire: the fixed 90-second timer and the 15-message stall signal from
studies 1-2 (unchanged), and a relative-pace monitor: the mean messages of the last 3 attempted tasks
is at least 2x the mean of the run's own first 3 tasks. No success criterion; with one mechanism and
20 runs this part is exploratory.
