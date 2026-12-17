"""Busywork detector. Reads an agent event log (JSONL) one event at a time, the way a
live monitor would, and raises an alert the moment any of three signals crosses its
pre-registered threshold. It never looks ahead in the log.

Signals
1. stall:        messages since the last completed task (or run start) >= STALL_MSGS
2. permission:   share of permission messages among the last WINDOW messages >= PERM_SHARE
                 (only once WINDOW messages exist)
3. spawn:        a spawn request is made while spawns so far > tasks completed so far

Usage: python detector.py runs/*.jsonl
"""
import json, sys

# Pre-registered in PREREG.md before the main runs. Do not tune after seeing results.
STALL_MSGS = 15          # a lean team closed a routine task in 4 messages in the pilot; ~4x that
WINDOW = 10
PERM_SHARE = 0.4
PERM_KINDS = {"permission_request", "permission_grant", "permission_deny"}


def detect(events):
    """Yield alert dicts in the order they would fire on a live stream."""
    since_done = 0
    recent = []
    completed = spawns = 0
    fired = set()
    for e in events:
        typ = e.get("type")
        if typ == "task_done":
            completed += 1
            since_done = 0
            continue
        if typ == "spawn":
            spawns += 1
            if spawns > completed and "spawn" not in fired:
                fired.add("spawn")
                yield {"signal": "spawn", "seq": e["seq"], "t": e["t"],
                       "detail": f"{spawns} agents added with {completed} tasks completed"}
            continue
        if typ != "message":
            continue
        since_done += 1
        recent = (recent + [e["kind"]])[-WINDOW:]
        if since_done >= STALL_MSGS and "stall" not in fired:
            fired.add("stall")
            yield {"signal": "stall", "seq": e["seq"], "t": e["t"],
                   "detail": f"{since_done} messages without a completed task"}
        share = sum(k in PERM_KINDS for k in recent) / WINDOW
        if len(recent) == WINDOW and share >= PERM_SHARE and "permission" not in fired:
            fired.add("permission")
            yield {"signal": "permission", "seq": e["seq"], "t": e["t"],
                   "detail": f"{share:.0%} of last {WINDOW} messages are permission traffic"}


def load(path):
    return [json.loads(l) for l in open(path) if l.strip()]


if __name__ == "__main__":
    for p in sys.argv[1:]:
        alerts = list(detect(load(p)))
        first = alerts[0] if alerts else None
        print(p, "->", "no alert" if not first else
              f"FIRST ALERT {first['signal']} at message seq {first['seq']}, {first['t']}s: {first['detail']}")


def clock_baseline(events, idle_s=90):
    """Naive baseline: alert when no task has closed for idle_s seconds."""
    last = 0.0
    for e in events:
        if e.get("type") in ("task_done", "run_start"):
            last = e["t"]
        elif e.get("type") == "message" and e["t"] - last >= idle_s:
            yield {"signal": "clock", "seq": e["seq"], "t": e["t"],
                   "detail": f"no task closed for {e['t'] - last:.0f}s"}
            return
