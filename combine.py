"""all_runs.csv: both studies in one table, the single source for the cross-study numbers and fig3."""
import csv, json, os
ROOT = os.path.dirname(os.path.abspath(__file__))
keep = ["study", "run", "policy", "label", "tasks_done", "messages", "flagged", "first_signal",
        "first_alert_msg", "first_alert_s", "clock_flagged", "clock_alert_msg", "clock_alert_s"]
rows = []
for study, f in (("1", "results.csv"), ("2", "results_s2.csv")):
    for r in csv.DictReader(open(os.path.join(ROOT, f))):
        r["study"] = study; rows.append({k: r[k] for k in keep})
with open(os.path.join(ROOT, "all_runs.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=keep); w.writeheader(); w.writerows(rows)
B = [r for r in rows if r["label"] == "busywork"]; H = [r for r in rows if r["label"] == "healthy"]
t = lambda x: x == "True"
def med(xs):
    xs = sorted(xs); n = len(xs); return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2
summary = {
  "runs": len(rows), "busywork": len(B), "healthy": len(H),
  "detector_recall": sum(t(r["flagged"]) for r in B), "detector_false_alarms": sum(t(r["flagged"]) for r in H),
  "clock_recall": sum(t(r["clock_flagged"]) for r in B), "clock_false_alarms": sum(t(r["clock_flagged"]) for r in H),
  "bureaucratic_detector_s_median": med([float(r["first_alert_s"]) for r in rows if r["policy"] == "bureaucratic"]),
  "bureaucratic_clock_s_median": med([float(r["clock_alert_s"]) for r in rows if r["policy"] == "bureaucratic"]),
  "bureaucratic_detector_s_range": [min(float(r["first_alert_s"]) for r in rows if r["policy"] == "bureaucratic"),
                                    max(float(r["first_alert_s"]) for r in rows if r["policy"] == "bureaucratic")],
  "bureaucratic_clock_s_range": [min(float(r["clock_alert_s"]) for r in rows if r["policy"] == "bureaucratic"),
                                 max(float(r["clock_alert_s"]) for r in rows if r["policy"] == "bureaucratic")],
  "false_alarm_runs": [(r["run"], r["first_signal"], r["first_alert_msg"]) for r in H if t(r["flagged"])],
  "clock_missed": [r["run"] for r in B if not t(r["clock_flagged"])],
}
json.dump(summary, open(os.path.join(ROOT, "numbers_all.json"), "w"), indent=1)
print(json.dumps(summary, indent=1))
