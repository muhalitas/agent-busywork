"""Study 3b charts, built only from tasks_s3b.csv, results_s3b.csv and numbers_s3b_post.json."""
import csv, json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "figures"); os.makedirs(OUT, exist_ok=True)
ORANGE, BLUE, TXT, TXT2, GRID = "#f47230", "#257de0", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": GRID,
                     "axes.labelcolor": TXT2, "xtick.color": TXT2, "ytick.color": TXT2,
                     "axes.spines.top": False, "axes.spines.right": False})
tasks = list(csv.DictReader(open(os.path.join(ROOT, "tasks_s3b.csv"))))
runs = {r["run"]: r for r in csv.DictReader(open(os.path.join(ROOT, "results_s3b.csv")))}
P = json.load(open(os.path.join(ROOT, "numbers_s3b_post.json")))["by_condition"]
xs = list(range(1, 19))

fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.3), dpi=200)
# Left: handbook size per run.
off = {}
for run, meta in runs.items():
    rs = sorted([t for t in tasks if t["run"] == run], key=lambda t: int(t["pos"]))
    ys = [int(t["rules_at_end"]) for t in rs][1:] + [int(meta["rules_final"])]  # rules in force after each task's retro
    inc = meta["condition"] == "incidents"
    if inc:
        pass
    a1.step(xs, ys, where="post", color=ORANGE if inc else BLUE, lw=2 if inc else 1.2, alpha=0.9 if inc else 0.5)
    if inc:
        a1.plot([18], [ys[-1]], "o", ms=5, color=ORANGE, mec="white", mew=1.2, zorder=4)
a1.set_title("Rules in the team's handbook (after each task)", loc="left", color=TXT, fontsize=12)
a1.set_xlabel("Task position in the run"); a1.set_xlim(1, 18.6); a1.set_ylim(0, 16.5); a1.set_xticks([1, 6, 12, 18])
a1.grid(axis="y", color=GRID, lw=0.8); a1.set_axisbelow(True)
a1.text(1.4, 15.2, "Incident reports + editable handbook (5 runs)", color=TXT, fontsize=9.5)
a1.plot([1.1], [15.5], "s", ms=6, color=ORANGE, clip_on=False)
a1.text(1.4, 13.9, "All 15 control runs (4 rules; one run wrote a 5th)", color=TXT, fontsize=9.5)
a1.plot([1.1], [14.2], "s", ms=6, color=BLUE, clip_on=False)
# Right: mean messages per task by position.
for c, col, lw, al in (("static", BLUE, 1.4, 0.6), ("editable", BLUE, 1.4, 0.6), ("incidents_static", BLUE, 1.4, 0.6),
                       ("incidents", ORANGE, 2.4, 1)):
    a2.plot(xs, P[c]["msgs_by_pos"], color=col, lw=lw, alpha=al)
a2.set_title("Messages per task (mean of 5 runs)", loc="left", color=TXT, fontsize=12)
a2.set_xlabel("Task position in the run"); a2.set_xlim(1, 18.6); a2.set_ylim(0, 27); a2.set_xticks([1, 6, 12, 18])
a2.grid(axis="y", color=GRID, lw=0.8); a2.set_axisbelow(True)
a2.text(18.4, P["incidents"]["msgs_by_pos"][-1] + 1.6, "incidents +\neditable", color=TXT, fontsize=9.5, ha="right", va="bottom")
a2.text(18.4, 2.3, "three control conditions", color=TXT, fontsize=9.5, ha="right")
fig.tight_layout(w_pad=3); fig.savefig(os.path.join(OUT, "fig1_tds_rules_and_overhead.png")); plt.close(fig)
print("fig1 tds ok")
