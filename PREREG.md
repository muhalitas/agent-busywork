# Pre-registration (written 17 Dec 2026, before the main runs)

## Question
Can three signals in an ordinary agent event log flag busywork in a multi-agent team early,
without flagging teams that are simply doing normal review?

## Setup
- Team: planner, worker, approver, reporter. Helpers can be added on request (max 8 agents).
- Model: Claude Haiku via `claude -p`, no tools; every turn is one model call.
- Tasks: 5 routine Python functions with hidden unit tests (tasks.py). Cap: 40 messages per task.
- Policies: `lean`, `reviewed` (normal code review), `bureaucratic` (modeled on the failure in
  Anthropic's 15 Dec 2026 report: separate script, version, memo, dry run and report, each approved).
- 5 runs per policy.

## Pilot (disclosed)
One task (slugify) was run once under `lean` and once under `bureaucratic` to debug the harness.
Lean closed it in 4 messages; bureaucratic was approved at message ~13 and never closed in 40.
Thresholds below were set after this pilot. The `reviewed` policy was never run before this file.
Pilot logs are kept in runs/pilot/ and excluded from results.

## Detector thresholds (fixed)
- stall: 15 messages without a completed task
- permission: >= 40% of the last 10 messages are permission requests/grants/denials
- spawn: a helper is added while helpers added > tasks completed

## Outcomes
- Detection: share of bureaucratic runs flagged, and message index / seconds of the first alert.
- False alarms: share of lean and reviewed runs flagged (primary: reviewed).
- Overhead: messages, cost and tasks completed per policy.
- Lead time: first alert vs. the point where the run ends.

## Success criterion
All bureaucratic runs flagged before their 20th message, and at most 1 of 10 lean/reviewed runs flagged.
