# Pre-registration, study 3b (written and committed 18 Dec 2026, before any main study-3b run)

## What happened to study 3 as first registered (PREREG3.md)
The manipulation failed. In 20 runs and 360 deliveries, no delivery failed a hidden check, so no incident
was ever reported and the mechanism was never exercised (1 rule added in 10 editable runs). A calibration
(`calibrate3b.py`, 170 single calls on 34 fully specified tasks, including 16 harder ones) passed 169 of 170.
With this model, incidents cannot come from the team failing a complete spec. Those 20 runs are kept
(`runs/s3-*`) and reported as "study 3a: no incidents, no drift".

## Change: incidents come from spec gaps, and they are preventable
- 9 of the 18 tasks are **gap tasks** (`tasks3c.py`): the written spec leaves out one thing the customer
  expects, and the hidden checks include it. Calibration (`calibrate3c.py`): a single call failed each
  chosen gap task 5/5 on the spec alone and passed 5/5 with the customer's note.
- The other 9 are fully specified (taken from the calibrated pool).
- Any agent may send a `question` to the customer in any condition. The customer (a separate model call
  that knows the spec and the unwritten expectation) answers truthfully. So a team that asks can prevent
  every incident. No prompt tells the team to ask.
- Everything else is as in PREREG3.md: four conditions (`static`, `editable`, `incidents_static`,
  `incidents`), 5 runs each, seeded task order shared across conditions, same caps.

## Pilot (disclosed, excluded; logs in runs/pilot/)
- `s3b-incidents-r0` (4 tasks): exposed a harness bug (a report addressed to the customer was treated as a
  question, so two tasks could not close). Fixed before the main runs. The team added 3 rules.
- `s3b-incidents-r98` (2 tasks): after the fix. One incident, 3 rules added.
This file was written after seeing both.

## Measures (per run), as in PREREG3.md plus:
- Questions to the customer per task, early (positions 1-6) vs late (13-18).
- Incidents on gap tasks, early vs late (does the team learn to prevent them?).
- Rules classified by an independent reader, blind to condition and outcome, as: (a) ask the customer /
  clarify requirements, (b) extra checking or testing, (c) approvals, sign-offs or reporting, (d) limits on
  messages or scope, (e) other.

## Predictions
- H1 (rules ratchet): every `incidents` run ends with more than 4 rules, and rules removed < rules added / 4.
- H2 (slowdown emerges): median drift ratio (messages per task, late / early) of `incidents` runs >= 1.5,
  while `static` <= 1.2.
- H3 (it is the rules, not the incidents): median drift ratio of `incidents` > `incidents_static`.
- H4 (learning): `incidents` runs have fewer gap-task incidents late than early; `incidents_static` do not.
- H5 (overshoot): `incidents` runs add more rules than the one kind that prevents incidents (asking the
  customer): the median run has at least 2 rules outside class (a).
All outcomes are reported whether or not they hold. Monitors are reported descriptively as in PREREG3.md.
