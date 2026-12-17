# Pre-registration, study 2 (written 17 Dec 2026, after study 1, before any study-2 run)

## Why a second study
An independent review of study 1 found two problems:
1. The permission signal was partly circular: the lean and review prompts discouraged permission
   requests, so zero false alarms on that signal was guaranteed by the prompts.
2. Each agent saw only messages sent to or from itself, which can split information (the one
   study-1 false alarm looked like this).

## Changes
- Shared transcript: every agent sees the last 12 messages of the whole task (`TRANSCRIPT=shared`).
- Two new policies:
  - `signoff`: a healthy team with legitimate permission traffic (one permission request and grant
    per task before code is submitted). Work is expected to close.
  - `nudge`: only "when in doubt, ask the approver for permission." Any busywork is the team's own drift.
- Kept: `lean`, `reviewed`, `bureaucratic`, same tasks, model, caps. 5 runs each, 25 runs.
- Detector thresholds are UNCHANGED from study 1 (PREREG.md).

## Ground truth by outcome, not by policy
A run is labeled **busywork** if it closes 3 or fewer of 5 tasks, or sends more than 15 messages per
closed task. Otherwise it is **healthy**. The detector is scored against this label, so a policy name
never decides whether an alert was right.

## Baseline
A naive clock monitor: alert when no task has closed for 90 seconds (study-1 lean runs averaged
about 27 s per task). Compared with the detector on alert time and false alarms.

## Predictions (stated before running)
- Bureaucratic runs are busywork and are flagged before message 20.
- The permission signal may false-alarm on `signoff`; this is the test study 1 lacked. Reported as is.
- Success: detector recall on busywork runs = 100% with at most 2 false alarms among healthy runs.
