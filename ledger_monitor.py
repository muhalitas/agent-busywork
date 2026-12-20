"""Rule-ledger monitor, evaluated on the committed agent-busywork logs (studies 3a and 3b).
Alarm: the team has added at least K rules to its handbook and removed none.
Compared with the 90-second no-task-closed timer (detector.clock_baseline).
Run from the repository root: python3 ledger_monitor.py -> numbers_ledger.json, figures/fig5_ledger_alarm.png
K was chosen after looking at these logs: exploratory, not pre-registered."""
import json, glob, os
from detector import clock_baseline

def load(path):
    return [json.loads(line) for line in open(path)]

def scan(events, k):
    """Return alarm task position (the task whose retro or work produced the k-th rule), time, and per-task messages."""
    added = removed = 0
    alarm = alarm_t = None
    pos, cur, msgs = 0, 0, []
    for e in events:
        if e["type"] == "task_start":
            if pos:
                msgs.append(cur)
            pos, cur = e["pos"], 0
        elif e["type"] == "message" and e.get("phase") == "task":
            cur += 1
        elif e["type"] == "rule_add":
            added += 1
        elif e["type"] == "rule_remove":
            removed += 1
        if alarm is None and added >= k and removed == 0:
            alarm, alarm_t = pos, e["t"]
    msgs.append(cur)
    return {"added": added, "removed": removed, "alarm_task": alarm, "alarm_t": alarm_t, "msgs": msgs}

def timer(events):
    """Task position and time at which the 90 s no-task-closed timer fires."""
    hit = next(clock_baseline(events), None)
    if hit is None:
        return None, None
    pos = 0
    for e in events:
        if e["type"] == "task_start":
            pos = e["pos"]
        if e["seq"] == hit["seq"]:
            return pos, hit["t"]

def runs(pattern):
    return sorted(f for f in glob.glob(pattern))

S3A = [f for f in runs("runs/s3-*.jsonl") if not os.path.basename(f).startswith("s3b")]
GROUPS = {
    "rule_writing": runs("runs/s3b-incidents-r*.jsonl"),
    "editable_controls": runs("runs/s3b-editable-r*.jsonl") + [f for f in S3A if "-editable-" in f or "-incidents-r" in f],
    "fixed_handbook_controls": runs("runs/s3b-static-r*.jsonl") + runs("runs/s3b-incidents_static-r*.jsonl")
                               + [f for f in S3A if "-static-" in f or "incidents_static" in f],
}
CONTROL_MEAN = json.load(open("numbers_s3b_post.json"))["by_condition"]["static"]["msgs_per_task"]

out = {"baseline_msgs_per_task (incidents off, fixed handbook)": CONTROL_MEAN,
       "groups": {g: len(fs) for g, fs in GROUPS.items()}, "by_k": {}, "timer": {}}
for k in (1, 2, 3):
    out["by_k"][k] = {g: {"flagged": sum(scan(load(f), k)["alarm_task"] is not None for f in fs),
                          "alarm_tasks": [scan(load(f), k)["alarm_task"] for f in fs if scan(load(f), k)["alarm_task"]]}
                      for g, fs in GROUPS.items()}
for g, fs in GROUPS.items():
    hits = [timer(load(f)) for f in fs]
    out["timer"][g] = {"flagged": sum(h[0] is not None for h in hits)}

detail = []
tot = after = 0.0
tasks_left = 0
for f in GROUPS["rule_writing"]:
    ev = load(f)
    r = scan(ev, 2)
    tp, tt = timer(ev)
    excess = [max(0.0, m - CONTROL_MEAN) for m in r["msgs"]]
    a = r["alarm_task"]
    detail.append({"run": os.path.basename(f)[:-6], "rules_added": r["added"], "ledger_after_task": a,
                   "ledger_t_s": round(r["alarm_t"]), "timer_task": tp, "timer_t_s": round(tt),
                   "excess_share_after_ledger": round(sum(excess[a:]) / sum(excess), 3), "msgs": r["msgs"]})
    tot += sum(excess); after += sum(excess[a:]); tasks_left += len(r["msgs"]) - a
out["rule_writing_runs"] = detail
out["k2_excess_share_after_alarm_pooled"] = round(after / tot, 3)
out["k2_tasks_still_ahead_share"] = round(tasks_left / (18 * len(detail)), 3)
json.dump(out, open("numbers_ledger.json", "w"), indent=1)

# Figure 2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ORANGE, LIGHT, TXT, TXT2, GRID, BLUE = "#f47230", "#f9c2a3", "#191919", "#666666", "#e6e6e6", "#257de0"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GRID,
                     "axes.labelcolor": TXT2, "xtick.color": TXT2, "ytick.color": TXT2})
fig, axes = plt.subplots(len(detail), 1, figsize=(10, 7.6), sharex=True, sharey=True)
for i, (ax, r) in enumerate(zip(axes, detail)):
    xs = range(1, len(r["msgs"]) + 1)
    a = r["ledger_after_task"]
    ax.bar(xs, r["msgs"], width=0.72, color=[LIGHT if x <= a else ORANGE for x in xs], edgecolor="white", linewidth=1)
    ax.axhline(CONTROL_MEAN, color=TXT2, lw=1, ls=(0, (3, 3)))
    ax.axvline(a + 0.5, color=TXT, lw=1.6)
    t = r["timer_task"]
    ax.plot([t], [44], marker="v", ms=8, color=BLUE, mec="white", mew=1, clip_on=False, zorder=5)
    ax.set_yticks([0, 20, 40]); ax.set_ylim(0, 46)
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.text(18.8, 22, f"Team {i+1}\n+{r['rules_added']} rules,\n0 removed", color=TXT2, fontsize=9, va="center")
from matplotlib.lines import Line2D
fig.legend(handles=[Line2D([], [], color=TXT, lw=1.6, label="Ledger alarm: 2nd rule added, none removed"),
                    Line2D([], [], color=BLUE, marker="v", ls="", ms=8, label="90-second no-task-closed timer"),
                    Line2D([], [], color=TXT2, lw=1, ls=(0, (3, 3)), label=f"Baseline teams' average ({CONTROL_MEAN})")],
           loc="upper left", bbox_to_anchor=(0.06, 0.995), ncol=3, frameon=False, fontsize=9, labelcolor=TXT)
axes[-1].set_xticks([1, 6, 12, 18]); axes[-1].set_xlabel("Task position in the run")
axes[2].set_ylabel("Messages per task")
fig.subplots_adjust(left=0.07, right=0.89, top=0.93, bottom=0.08, hspace=0.5)
fig.savefig("figures/fig5_ledger_alarm.png", dpi=200)
print(json.dumps({k: v for k, v in out.items() if k != "rule_writing_runs"}, indent=1))
for r in detail: print({k: v for k, v in r.items() if k != "msgs"})
