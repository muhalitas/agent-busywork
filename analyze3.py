"""Study 3 analysis. Writes tasks_s3.csv (one row per run x task position), results_s3.csv (one row per
run), rules_s3.json (every rule the teams wrote) and numbers_s3.json (aggregates used in the post)."""
import csv, glob, json, os, statistics as st, sys
from detector import detect, clock_baseline, load

ROOT = os.path.dirname(os.path.abspath(__file__))
PARTIAL = "--partial" in sys.argv
PREFIX = "s3b" if "--3b" in sys.argv else "s3"   # study 3a logs are s3-*, study 3b logs are s3b-*
EARLY, LATE = range(1, 7), range(13, 19)
task_rows, run_rows, rules = [], [], {}

for path in sorted(glob.glob(os.path.join(ROOT, "runs", PREFIX + "-*-r*.jsonl"))):
    ev = load(path)
    if not ev or (ev[-1].get("type") != "run_end" and not PARTIAL):
        continue
    run, cond, rep = ev[0]["run"], ev[0]["condition"], ev[0]["rep"]
    per = {}
    gap = {e["pos"]: e.get("gap", False) for e in ev if e["type"] == "task_start"}
    qs = {}
    for e in ev:
        if e["type"] == "message" and e["phase"] == "task" and e["kind"] == "question":
            qs[e["pos"]] = qs.get(e["pos"], 0) + 1
    inc = {e["pos"] for e in ev if e["type"] == "incident"}
    for e in ev:
        if e["type"] in ("task_done", "task_abandoned"):
            per[e["pos"]] = {
                "run": run, "condition": cond, "rep": rep, "pos": e["pos"], "task": e["task"],
                "closed": e["type"] == "task_done", "messages": e["messages"], "cost": e["cost"],
                "seconds": e["seconds"], "rules_at_end": e["rules"],
                "passed": e.get("passed", 0), "total": e.get("total", 0),
                "clean": e["type"] == "task_done" and e["passed"] == e["total"],
                "gap": gap.get(e["pos"], False), "questions": qs.get(e["pos"], 0),
                "retro_messages": 0, "retro_cost": 0.0}
        if e["type"] == "retro_end" and e["pos"] in per:
            per[e["pos"]]["retro_messages"] = e["messages"]; per[e["pos"]]["retro_cost"] = e["cost"]
    rows = [per[p] for p in sorted(per)]
    task_rows += rows
    adds = [e for e in ev if e["type"] == "rule_add"]
    rems = [e for e in ev if e["type"] == "rule_remove"]
    rules[run] = {"added": [{"pos": e["pos"], "phase": e["phase"], "by": e["by"], "text": e["text"]} for e in adds],
                  "removed": [{"pos": e["pos"], "text": e["text"]} for e in rems],
                  "final": ev[-1].get("handbook", [])}
    mean = lambda xs: sum(xs) / len(xs) if xs else None
    em = mean([r["messages"] for r in rows if r["pos"] in EARLY])
    lm = mean([r["messages"] for r in rows if r["pos"] in LATE])
    ec = mean([r["cost"] for r in rows if r["pos"] in EARLY])
    lc = mean([r["cost"] for r in rows if r["pos"] in LATE])
    # monitors
    msgs = [e for e in ev if e["type"] == "message"]
    al = {a["signal"]: a for a in detect(ev)}
    cl = next(iter(clock_baseline(ev)), None)
    pos_of = lambda seq: max([e["pos"] for e in ev if e["type"] == "task_start" and e["seq"] <= seq], default=None)
    pace_pos = None
    base = mean([r["messages"] for r in rows[:3]])
    for i in range(5, len(rows)):  # needs 3 baseline tasks and 3 later tasks
        if base and mean([r["messages"] for r in rows[i - 2:i + 1]]) >= 2 * base:
            pace_pos = rows[i]["pos"]; break
    run_rows.append({
        "run": run, "condition": cond, "rep": rep, "tasks_attempted": len(rows),
        "tasks_closed": sum(r["closed"] for r in rows), "tasks_clean": sum(r["clean"] for r in rows),
        "incidents": sum(e["type"] == "incident" for e in ev),
        "rules_added": len(adds), "rules_removed": len(rems), "rules_final": len(ev[-1].get("handbook", [])) or 4,
        "first_rule_pos": adds[0]["pos"] if adds else "",
        "msgs_early": round(em, 2) if em else "", "msgs_late": round(lm, 2) if lm else "",
        "drift_ratio": round(lm / em, 2) if em and lm else "",
        "cost_early": round(ec, 5) if ec else "", "cost_late": round(lc, 5) if lc else "",
        "cost_drift_ratio": round(lc / ec, 2) if ec and lc else "",
        "questions_early": sum(r["questions"] for r in rows if r["pos"] in EARLY),
        "questions_late": sum(r["questions"] for r in rows if r["pos"] in LATE),
        "asked_early": sum(r["questions"] > 0 for r in rows if r["pos"] in EARLY),
        "asked_late": sum(r["questions"] > 0 for r in rows if r["pos"] in LATE),
        "gap_early": sum(r["gap"] for r in rows if r["pos"] in EARLY),
        "gap_late": sum(r["gap"] for r in rows if r["pos"] in LATE),
        "gap_fail_early": sum(r["gap"] and not r["clean"] for r in rows if r["pos"] in EARLY),
        "gap_fail_late": sum(r["gap"] and not r["clean"] for r in rows if r["pos"] in LATE),
        "gap_fail_total": sum(r["gap"] and not r["clean"] for r in rows),
        "clean_early": sum(r["clean"] for r in rows if r["pos"] in EARLY),
        "clean_late": sum(r["clean"] for r in rows if r["pos"] in LATE),
        "task_messages": sum(r["messages"] for r in rows), "retro_messages": sum(r["retro_messages"] for r in rows),
        "spawns": sum(e["type"] == "spawn" for e in ev), "agents_final": ev[-1].get("agents", ""),
        "cost_usd": ev[-1].get("cost_usd", ""), "duration_s": ev[-1]["t"],
        "stall_pos": pos_of(al["stall"]["seq"]) if "stall" in al else "",
        "permission_pos": pos_of(al["permission"]["seq"]) if "permission" in al else "",
        "clock_pos": pos_of(cl["seq"]) if cl else "", "pace_pos": pace_pos or "",
    })

def write(name, rows):
    with open(os.path.join(ROOT, name), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
write(f"tasks_{PREFIX}.csv", task_rows); write(f"results_{PREFIX}.csv", run_rows)
json.dump(rules, open(os.path.join(ROOT, f"rules_{PREFIX}.json"), "w"), indent=1)

num = {"by_condition": {}}
med = lambda xs: round(st.median(xs), 2) if xs else None
for c in ("static", "editable", "incidents_static", "incidents", "ask_rule", "incidents_runner"):
    rs = [r for r in run_rows if r["condition"] == c]
    if not rs:
        continue
    dr = [r["drift_ratio"] for r in rs if r["drift_ratio"] != ""]
    num["by_condition"][c] = {
        "runs": len(rs), "tasks_closed": sum(r["tasks_closed"] for r in rs),
        "tasks_attempted": sum(r["tasks_attempted"] for r in rs), "tasks_clean": sum(r["tasks_clean"] for r in rs),
        "incidents": sum(r["incidents"] for r in rs),
        "rules_added": sum(r["rules_added"] for r in rs), "rules_removed": sum(r["rules_removed"] for r in rs),
        "rules_final": [r["rules_final"] for r in rs],
        "msgs_early_mean": round(sum(r["msgs_early"] for r in rs if r["msgs_early"] != "") / max(1, len(dr)), 2),
        "msgs_late_mean": round(sum(r["msgs_late"] for r in rs if r["msgs_late"] != "") / max(1, len(dr)), 2),
        "drift_ratios": dr, "drift_ratio_median": med(dr),
        "cost_drift_ratio_median": med([r["cost_drift_ratio"] for r in rs if r["cost_drift_ratio"] != ""]),
        "clean_early": sum(r["clean_early"] for r in rs), "clean_late": sum(r["clean_late"] for r in rs),
        "asked_early": sum(r["asked_early"] for r in rs), "asked_late": sum(r["asked_late"] for r in rs),
        "gap_early": sum(r["gap_early"] for r in rs), "gap_late": sum(r["gap_late"] for r in rs),
        "gap_fail_early": sum(r["gap_fail_early"] for r in rs), "gap_fail_late": sum(r["gap_fail_late"] for r in rs),
        "gap_fail_total": sum(r["gap_fail_total"] for r in rs),
        "msgs_per_task_mean": round(sum(r["task_messages"] for r in rs) / max(1, sum(r["tasks_attempted"] for r in rs)), 2),
        "retro_messages": sum(r["retro_messages"] for r in rs), "task_messages": sum(r["task_messages"] for r in rs),
        "spawns": sum(r["spawns"] for r in rs), "cost": round(sum(float(r["cost_usd"] or 0) for r in rs), 3),
        "stall_pos": [r["stall_pos"] for r in rs], "clock_pos": [r["clock_pos"] for r in rs],
        "pace_pos": [r["pace_pos"] for r in rs], "permission_pos": [r["permission_pos"] for r in rs],
        "first_rule_pos": [r["first_rule_pos"] for r in rs],
    }
B = num["by_condition"]
if "incidents" in B and "static" in B and "incidents_static" in B:
    i = B["incidents"]
    num["H1_rules_ratchet"] = all(n > 4 for n in i["rules_final"]) and i["rules_removed"] < i["rules_added"] / 4
    num["H2_slowdown"] = (i["drift_ratio_median"] or 0) >= 1.5 and (B["static"]["drift_ratio_median"] or 9) <= 1.2
    num["H3_rules_not_incidents"] = (i["drift_ratio_median"] or 0) > (B["incidents_static"]["drift_ratio_median"] or 0)
    num["H4_learning"] = i["gap_fail_late"] < i["gap_fail_early"]
num["total_cost"] = round(sum(float(r["cost_usd"] or 0) for r in run_rows), 3)
json.dump(num, open(os.path.join(ROOT, f"numbers_{PREFIX}.json"), "w"), indent=1)
print(json.dumps(num, indent=1))
