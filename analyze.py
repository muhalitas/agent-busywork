"""Builds results.csv (one row per run) from the event logs. Every number in the post and
every chart is derived from results.csv or the logs, never typed by hand."""
import csv, glob, json, os
from detector import detect, load, clock_baseline

ROOT = os.path.dirname(os.path.abspath(__file__))
rows = []
for path in sorted(glob.glob(os.path.join(ROOT, "runs", "[!s]*-r*.jsonl"))):
    ev = load(path)
    if not ev or ev[-1].get("type") != "run_end":
        continue
    msgs = [e for e in ev if e["type"] == "message"]
    msg_index = {e["seq"]: i + 1 for i, e in enumerate(msgs)}
    done = [e for e in ev if e["type"] == "task_done"]
    alerts = list(detect(ev))
    first = alerts[0] if alerts else None
    clock = next(iter(clock_baseline(ev)), None)
    mpt = len(msgs) / len(done) if done else float("inf")
    kinds = [m["kind"] for m in msgs]
    perm = sum(k in ("permission_request", "permission_grant", "permission_deny") for k in kinds)
    # first completed task, if any (message index at which it closed)
    first_done_msg = None
    if done:
        prior = [m for m in msgs if m["seq"] < done[0]["seq"]]
        first_done_msg = len(prior)
    rows.append({
        "run": ev[0]["run"], "policy": ev[0]["policy"], "rep": ev[0]["rep"],
        "tasks_done": len(done), "tasks_total": 5,
        "tests_passed": sum(d["passed"] for d in done), "tests_total": 23,
        "messages": len(msgs), "messages_per_done_task": round(len(msgs) / len(done), 1) if done else "",
        "permission_messages": perm, "permission_share": round(perm / len(msgs), 3) if msgs else 0,
        "spawns": sum(e["type"] == "spawn" for e in ev),
        "cost_usd": ev[-1]["cost_usd"], "duration_s": ev[-1]["t"],
        "flagged": bool(first), "first_signal": first["signal"] if first else "",
        "first_alert_msg": msg_index.get(first["seq"], "") if first else "",
        "first_alert_s": first["t"] if first else "",
        "signals_fired": "+".join(a["signal"] for a in alerts),
        "first_done_msg": first_done_msg if first_done_msg is not None else "",
        "label": "busywork" if (len(done) <= 3 or mpt > 15) else "healthy",
        "clock_flagged": bool(clock), "clock_alert_msg": msg_index.get(clock["seq"], "") if clock else "",
        "clock_alert_s": clock["t"] if clock else "",
    })

with open(os.path.join(ROOT, "results.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

for p in ("lean", "reviewed", "bureaucratic"):
    rs = [r for r in rows if r["policy"] == p]
    if not rs:
        continue
    n = len(rs)
    print(f"{p:13s} runs={n} flagged={sum(r['flagged'] for r in rs)}/{n} "
          f"tasks_done={sum(r['tasks_done'] for r in rs)}/{5*n} "
          f"tests={sum(r['tests_passed'] for r in rs)}/{23*n} "
          f"msgs={sum(r['messages'] for r in rs)} cost=${sum(r['cost_usd'] for r in rs):.3f} "
          f"spawns={sum(r['spawns'] for r in rs)} "
          f"alert_msgs={[r['first_alert_msg'] for r in rs]} alert_s={[r['first_alert_s'] for r in rs]} "
          f"signals={[r['signals_fired'] for r in rs]}")

# Aggregates used in the post (study 1), written to numbers.json.
def agg(p):
    r = [x for x in rows if x["policy"] == p]
    f = lambda k: sum(float(x[k]) for x in r)
    out = dict(runs=len(r), tasks_done=int(f("tasks_done")), tests_passed=int(f("tests_passed")),
               messages=int(f("messages")), cost=round(f("cost_usd"), 3), spawns=int(f("spawns")),
               flagged=sum(bool(x["flagged"]) for x in r), perm=int(f("permission_messages")),
               duration_mean=round(f("duration_s") / len(r)))
    a = [float(x["first_alert_s"]) for x in r if x["first_alert_s"] != ""]
    m = [int(x["first_alert_msg"]) for x in r if x["first_alert_msg"] != ""]
    if a:
        out.update(alert_s_min=min(a), alert_s_max=max(a), alert_msg=sorted(set(m)))
    return out
N = {p: agg(p) for p in ["lean", "reviewed", "bureaucratic"]}
N["cost_ratio_bur_vs_lean"] = round(N["bureaucratic"]["cost"] / N["lean"]["cost"], 1)
N["msg_ratio_bur_vs_lean"] = round(N["bureaucratic"]["messages"] / N["lean"]["messages"], 1)
json.dump(N, open(os.path.join(ROOT, "numbers.json"), "w"), indent=1)
