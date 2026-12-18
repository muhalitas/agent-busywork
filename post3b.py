"""Extra study-3b aggregates for the post (numbers_s3b_post.json) and the blind rule list
(rules_s3b_blind.json: shuffled rule texts with ids only, no run or condition)."""
import csv, glob, json, os, random
from detector import load, PERM_KINDS

ROOT = os.path.dirname(os.path.abspath(__file__))
tasks = list(csv.DictReader(open(os.path.join(ROOT, "tasks_s3b.csv"))))
for r in tasks:
    for k in ("pos", "messages", "questions", "rules_at_end", "retro_messages"): r[k] = int(r[k])
    r["cost"] = float(r["cost"]); r["seconds"] = float(r["seconds"])
    for k in ("closed", "clean", "gap"): r[k] = r[k] == "True"
conds = [c for c in ["static", "editable", "incidents_static", "incidents", "ask_rule", "incidents_runner"]
         if any(r["condition"] == c for r in tasks)]
out = {"by_condition": {}}
mean = lambda xs: round(sum(xs) / len(xs), 2) if xs else None
for c in conds:
    rs = [r for r in tasks if r["condition"] == c]
    gap = [r for r in rs if r["gap"]]; asked = [r for r in gap if r["questions"] > 0]
    notasked = [r for r in gap if r["questions"] == 0]
    kinds, spawn_runs = {}, set()
    for p in glob.glob(os.path.join(ROOT, "runs", f"s3b-{c}-r[1-5].jsonl")):
        for e in load(p):
            if e["type"] == "message": kinds[e["kind"]] = kinds.get(e["kind"], 0) + 1
            if e["type"] == "spawn": spawn_runs.add(e["run"])
    tot = sum(kinds.values())
    out["by_condition"][c] = {
        "tasks": len(rs), "closed": sum(r["closed"] for r in rs), "clean": sum(r["clean"] for r in rs),
        "unclosed": sum(not r["closed"] for r in rs),
        "msgs_per_task": mean([r["messages"] for r in rs]), "seconds_per_task": mean([r["seconds"] for r in rs]),
        "cost_tasks": round(sum(r["cost"] for r in rs), 3),
        "tasks_with_question": sum(r["questions"] > 0 for r in rs),
        "gap_tasks": len(gap), "gap_clean": sum(r["clean"] for r in gap),
        "gap_asked": len(asked), "gap_asked_clean": sum(r["clean"] for r in asked),
        "gap_not_asked": len(notasked), "gap_not_asked_clean": sum(r["clean"] for r in notasked),
        "full_tasks": len(rs) - len(gap), "full_clean": sum(r["clean"] for r in rs if not r["gap"]),
        "full_unclosed": sum(not r["closed"] for r in rs if not r["gap"]),
        "messages_all": tot, "permission_messages": sum(v for k, v in kinds.items() if k in PERM_KINDS),
        "memo_messages": kinds.get("memo", 0), "question_messages": kinds.get("question", 0),
        "spawn_runs": len(spawn_runs),
        "msgs_by_pos": [mean([r["messages"] for r in rs if r["pos"] == p]) for p in range(1, 19)],
        "rules_by_pos": [mean([r["rules_at_end"] for r in rs if r["pos"] == p]) for p in range(1, 19)],
    }
# Step change inside the `incidents` runs: tasks before the run's first rule vs after it.
rules = json.load(open(os.path.join(ROOT, "rules_s3b.json")))
before, after, per_run = [], [], {}
for run, v in rules.items():
    if not run.startswith("s3b-incidents-r"): continue
    first = min(a["pos"] for a in v["added"])
    rs = [r for r in tasks if r["run"] == run]
    b = [r["messages"] for r in rs if r["pos"] <= first]   # the first rule is written in the retro AFTER task `first`
    a = [r["messages"] for r in rs if r["pos"] > first]
    before += b; after += a
    per_run[run] = {"first_rule_after_task": first, "msgs_before": mean(b), "msgs_after": mean(a),
                    "rules_final": len(v["final"]), "added": len(v["added"]), "removed": len(v["removed"]),
                    "rules_in_retro": sum(x["phase"] == "retro" for x in v["added"])}
out["incidents_step"] = {"msgs_before_first_rule": mean(before), "n_before": len(before),
                         "msgs_after_first_rule": mean(after), "n_after": len(after), "per_run": per_run}
i, s = out["by_condition"]["incidents"], out["by_condition"]["static"]
out["ratios_incidents_vs_static"] = {"msgs_per_task": round(i["msgs_per_task"] / s["msgs_per_task"], 1),
                                     "seconds_per_task": round(i["seconds_per_task"] / s["seconds_per_task"], 1)}
num = json.load(open(os.path.join(ROOT, "numbers_s3b.json")))
out["ratios_incidents_vs_static"]["cost_run"] = round(num["by_condition"]["incidents"]["cost"] / num["by_condition"]["static"]["cost"], 1)
json.dump(out, open(os.path.join(ROOT, "numbers_s3b_post.json"), "w"), indent=1)

ORIG = ("s3b-static-", "s3b-editable-", "s3b-incidents_static-", "s3b-incidents-")   # the four pre-registered 3b conditions
blind = [{"text": a["text"]} for run, v in rules.items() if run.startswith(ORIG) for a in v["added"]]
random.Random(7).shuffle(blind)
for n, b in enumerate(blind, 1): b["id"] = n
json.dump(blind, open(os.path.join(ROOT, "rules_s3b_blind.json"), "w"), indent=1)
key = {b["text"]: b["id"] for b in blind}
json.dump({run: [key[a["text"]] for a in v["added"]] for run, v in rules.items() if v["added"] and run.startswith(ORIG)},
          open(os.path.join(ROOT, "rules_s3b_key.json"), "w"), indent=1)
print(json.dumps({k: v for k, v in out.items()}, indent=1))

# Blind classification (rules_s3b_classified.json, written by an independent rater who saw only
# rules_s3b_blind.json). Present only after that rating exists.
cpath = os.path.join(ROOT, "rules_s3b_classified.json")
if os.path.exists(cpath):
    import statistics
    cls = {c["id"]: c for c in json.load(open(cpath))}
    keymap = json.load(open(os.path.join(ROOT, "rules_s3b_key.json")))
    agg = {"a": 0, "b": 0, "c": 0, "d": 0, "e": 0}; ne = ts = 0; outside = []; per = {}
    for run, ids in keymap.items():
        if not run.startswith("s3b-incidents-r"): continue
        cs = [cls[i] for i in ids]
        for c in cs: agg[c["class"]] += 1
        ne += sum(c["needs_execution"] for c in cs); ts += sum(c["task_specific"] for c in cs)
        outside.append(sum(c["class"] != "a" for c in cs))
        per[run] = {k: sum(c["class"] == k for c in cs) for k in "abcde"}
    out["rule_classes"] = {"incidents_runs_total": sum(agg.values()), "by_class": agg, "needs_execution": ne,
                           "task_specific": ts, "outside_a_per_run": outside,
                           "outside_a_median": statistics.median(outside), "per_run": per,
                           "H5_overshoot": statistics.median(outside) >= 2}
    json.dump(out, open(os.path.join(ROOT, "numbers_s3b_post.json"), "w"), indent=1)
    print(json.dumps(out["rule_classes"]))
