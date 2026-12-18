# Repository history note

- `PREREG.md` (study 1) was written at 10:07 UTC on 17 Dec 2026, before the 15 main runs started.
  The repository had no git yet. Its commit (31b6397) carries the file's modification time as its
  date, but it was actually committed at 10:22 UTC, after study 1 had run and been analyzed.
- `PREREG2.md` (study 2) was written before the study-2 runs started and committed (ea9c3b7) while
  they were running, before any study-2 analysis.
- Timestamps here are self-reported. Treat them as the author's account, not as proof.
- Provenance gap, studies 1-2: `team.py` and `detector.py` were first committed (ec4f14e) after the study-2
  options (sign-off and nudge prompts, shared transcript, clock baseline) had been added to them. The
  study-1 harness exactly as it ran is therefore not preserved as its own commit. Study-1 behavior is the
  default code path (`TRANSCRIPT` unset; lean, reviewed, bureaucratic policies), which those additions do not touch.
- Study 3 uses new files (`team3.py`, `tasks3.py`) so the study 1-2 code stays as committed. `PREREG3.md`,
  the harness and the two pilot logs were committed before any main study-3 run started.
