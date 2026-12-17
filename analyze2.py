"""Study 2: one row per run in results_s2.csv, scored against an outcome label (PREREG2.md),
plus the naive clock baseline. Every study-2 number in the post comes from here."""
import csv, glob, json, os
from detector import detect, clock_baseline, load, PERM_KINDS

ROOT = os.path.dirname(os.path.abspath(__file__))
rows = []
for path in sorted(glob.glob(os.path.join(ROOT, "runs", "s2-*-r*.jsonl"))):
    ev = load(path)
    if not ev or ev[-1].get("type") != "run_end":
        continue
    msgs = [e for e in ev if e["type"] == "message"]
    idx = {e["seq"]: i + 1 for i, e in enumerate(msgs)}
    done = [e for e in ev if e["type"] == "task_done"]
    mpt = len(msgs) / len(done) if done else float("inf")
    busy = len(done) <= 3 or mpt > 15
    al = list(detect(ev)); first = al[0] if al else None
    cl = next(iter(clock_baseline(ev)), None)
    perm = sum(m["kind"] in PERM_KINDS for m in msgs)
    rows.append({
        "run": ev[0]["run"], "policy": ev[0]["policy"], "rep": ev[0]["rep"],
        "tasks_done": len(done), "tests_passed": sum(d["passed"] for d in done),
        "messages": len(msgs), "msgs_per_done_task": round(mpt, 1) if done else "",
        "permission_messages": perm, "permission_share": round(perm / len(msgs), 3) if msgs else 0,
        "spawns": sum(e["type"] == "spawn" for e in ev), "cost_usd": ev[-1]["cost_usd"],
        "duration_s": ev[-1]["t"], "label": "busywork" if busy else "healthy",
        "flagged": bool(first), "first_signal": first["signal"] if first else "",
        "first_alert_msg": idx.get(first["seq"], "") if first else "",
        "first_alert_s": first["t"] if first else "",
        "signals_fired": "+".join(a["signal"] for a in al),
        "clock_flagged": bool(cl), "clock_alert_msg": idx.get(cl["seq"], "") if cl else "",
        "clock_alert_s": cl["t"] if cl else "",
    })
with open(os.path.join(ROOT, "results_s2.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

def score(flag_key, sig=None):
    tp = sum(r["label"] == "busywork" and (r[flag_key] if not sig else sig in r["signals_fired"]) for r in rows)
    fp = sum(r["label"] == "healthy" and (r[flag_key] if not sig else sig in r["signals_fired"]) for r in rows)
    return {"busywork_flagged": tp, "busywork_total": sum(r["label"] == "busywork" for r in rows),
            "healthy_flagged": fp, "healthy_total": sum(r["label"] == "healthy" for r in rows)}

out = {"detector": score("flagged"), "clock_baseline": score("clock_flagged"),
       "stall_only": score("flagged", "stall"), "permission_only": score("flagged", "permission"),
       "spawn_only": score("flagged", "spawn"), "by_policy": {}}
for p in ("lean", "reviewed", "signoff", "nudge", "bureaucratic"):
    rs = [r for r in rows if r["policy"] == p]
    if not rs: continue
    out["by_policy"][p] = {
        "runs": len(rs), "busywork_runs": sum(r["label"] == "busywork" for r in rs),
        "tasks_done": sum(r["tasks_done"] for r in rs), "tests_passed": sum(r["tests_passed"] for r in rs),
        "messages": sum(r["messages"] for r in rs), "permission_messages": sum(r["permission_messages"] for r in rs),
        "spawns": sum(r["spawns"] for r in rs), "cost": round(sum(r["cost_usd"] for r in rs), 3),
        "flagged": sum(r["flagged"] for r in rs), "clock_flagged": sum(r["clock_flagged"] for r in rs),
        "first_alerts": [(r["first_signal"], r["first_alert_msg"], r["first_alert_s"]) for r in rs],
        "clock_alerts": [(r["clock_alert_msg"], r["clock_alert_s"]) for r in rs],
        "signals": [r["signals_fired"] for r in rs]}
out["total_cost"] = round(sum(r["cost_usd"] for r in rows), 3)
json.dump(out, open(os.path.join(ROOT, "numbers_s2.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
