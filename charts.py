"""Static charts for the post, built only from the run logs and results.csv."""
import csv, glob, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from detector import load, detect, WINDOW, PERM_SHARE, PERM_KINDS, STALL_MSGS

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "figures"); os.makedirs(OUT, exist_ok=True)
COL = {"lean": "#257de0", "reviewed": "#00b894", "bureaucratic": "#f47230"}
LABEL = {"lean": "Lean", "reviewed": "Normal review", "bureaucratic": "Bureaucratic"}
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": GRID,
                     "axes.labelcolor": TXT2, "xtick.color": TXT2, "ytick.color": TXT2,
                     "axes.spines.top": False, "axes.spines.right": False})
rows = list(csv.DictReader(open(os.path.join(ROOT, "results.csv"))))

# Figure 1: rolling permission share by message, every run, with first alerts marked.
fig, ax = plt.subplots(figsize=(9, 4.8), dpi=200)
for path in sorted(glob.glob(os.path.join(ROOT, "runs", "[!s]*-r*.jsonl"))):
    ev = load(path)
    if ev[-1].get("type") != "run_end":
        continue
    pol = ev[0]["policy"]
    msgs = [e for e in ev if e["type"] == "message"][:120]
    xs, ys, recent = [], [], []
    for i, m in enumerate(msgs, 1):
        recent = (recent + [m["kind"]])[-WINDOW:]
        if len(recent) == WINDOW:
            xs.append(i); ys.append(sum(k in PERM_KINDS for k in recent) / WINDOW)
    ax.plot(xs, ys, color=COL[pol], lw=1.6, alpha=0.85)
    idx = {e["seq"]: i for i, e in enumerate([e for e in ev if e["type"] == "message"], 1)}
    al = next(iter(detect(ev)), None)
    if al and al["seq"] in idx and idx[al["seq"]] <= 120:
        x = idx[al["seq"]]
        y = ys[xs.index(x)] if x in xs else PERM_SHARE
        ax.plot([x], [y], "o", ms=8, mfc=COL[pol], mec="white", mew=2, zorder=5)
ax.axhline(PERM_SHARE, color=TXT2, lw=1, ls=(0, (4, 3)))
ax.text(121, PERM_SHARE + 0.02, "alert threshold", color=TXT2, fontsize=9, ha="right")
ax.set_xlim(0, 122); ax.set_ylim(0, 1.02)
ax.set_xlabel("Messages sent by the team (first 120)")
ax.set_ylabel(f"Permission traffic, last {WINDOW} messages")
ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
ax.grid(axis="y", color=GRID, lw=0.8)
for i, p in enumerate(["bureaucratic", "reviewed", "lean"]):
    ax.plot([0.80], [0.957 - i * 0.07], "s", color=COL[p], transform=ax.transAxes, ms=7, clip_on=False)
    ax.text(0.82, 0.95 - i * 0.07, LABEL[p] + (" (5 runs)" if p == "bureaucratic" else " (flat at 0%)"),
            color=TXT, transform=ax.transAxes, ha="left", fontsize=10)
ax.set_title("Dots mark the first alert. Orange: permission alert at message 10 in all 5 runs.\nGreen: the one alert in a normal-review run (a stall, not permission traffic).", loc="left", color=TXT, fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig1_permission_traffic.png")); plt.close(fig)

# Figure 2: what each policy produced: tasks closed and messages per run (5 runs each).
fig, axes = plt.subplots(1, 2, figsize=(9, 3.6), dpi=200)
order = ["lean", "reviewed", "bureaucratic"]
for ax, key, title in [(axes[0], "tasks_done", "Tasks closed (of 5)"),
                       (axes[1], "messages", "Messages sent")]:
    for i, p in enumerate(order):
        vals = [float(r[key]) for r in rows if r["policy"] == p]
        mean = sum(vals) / len(vals)
        ax.bar(i, mean, width=0.55, color=COL[p], alpha=0.35, edgecolor="none")
        ax.scatter([i + (j - 2) * 0.07 for j in range(len(vals))], vals, color=COL[p], s=28,
                   edgecolors="white", linewidths=1.5, zorder=3)
        fmt = f"{mean:.1f}" if key == "tasks_done" else f"{mean:.0f}"
        ax.text(i, max(vals) * 1.04 + (0.08 if key == "tasks_done" else 4), fmt, ha="center", va="bottom", color=TXT, fontsize=10)
    ax.set_ylim(0, (5.8 if key == "tasks_done" else 235))
    ax.set_xticks(range(3)); ax.set_xticklabels([LABEL[p] for p in order])
    ax.set_title(title, loc="left", color=TXT, fontsize=12)
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
fig.text(0.01, 0.01, "Bar and number = mean of 5 runs; dots = individual runs.", color=TXT2, fontsize=9)
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(os.path.join(OUT, "fig2_output_vs_messages.png")); plt.close(fig)
print("ok")

# Figure 3 (both studies): seconds to first alert on the 10 bureaucratic runs, detector vs. 90-second timer.
import json
allr = list(csv.DictReader(open(os.path.join(ROOT, "all_runs.csv"))))
S = json.load(open(os.path.join(ROOT, "numbers_all.json")))
bur = [r for r in allr if r["policy"] == "bureaucratic"]
fig, ax = plt.subplots(figsize=(9, 3.6), dpi=200)
spec = [("Three-signal detector", 1, "first_alert_s", S["detector_false_alarms"]),
        ("Timer: no task closed for 90 s", 0, "clock_alert_s", S["clock_false_alarms"])]
for name, y, key, fa in spec:
    xs = sorted(float(r[key]) for r in bur)
    jit = [(-0.09, 0.09)[i % 2] for i in range(len(xs))]
    ax.scatter(xs, [y + j for j in jit], s=46, color="#f47230", edgecolors="white", linewidths=1.5, zorder=3)
    ax.text(0, y + 0.3, f"{name}  ", color=TXT, fontsize=10.5, ha="left")
    ax.text(0, y - 0.38, f"False alarms on healthy runs: {fa} of {S['healthy']}", color=TXT2, fontsize=9.5, ha="left")
ax.set_yticks([]); ax.set_ylim(-0.6, 1.5); ax.set_xlim(0, 120)
ax.spines["left"].set_visible(False)
ax.set_xlabel("Seconds to first alert, 10 bureaucratic runs (both studies)")
ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
ax.set_title("The detector fires about a minute earlier; the plain timer raised no false alarms", loc="left", color=TXT, fontsize=11.5)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig3_detector_vs_timer.png")); plt.close(fig)
print("fig3 ok")
