"""Calibration for the gap tasks: a single Haiku call with the written spec only, and with the customer's
note added. A usable gap task fails without the note and passes with it. Writes calibration_3c.json."""
import json, re, subprocess
from concurrent.futures import ThreadPoolExecutor
from tasks3 import run_tests
from tasks3c import GAP

def one(a):
    t, with_note, i = a
    spec = t["spec"] + (" " + t["notes"] if with_note else "")
    cmd = ["claude", "-p", spec + "\n\nReply with only the Python code in one ```python block.",
           "--model", "haiku", "--system-prompt", "You are a careful Python programmer.",
           "--tools", "", "--strict-mcp-config", "--output-format", "json"]
    try:
        d = json.loads(subprocess.run(cmd, capture_output=True, text=True, timeout=180, cwd="/tmp").stdout)
        m = re.search(r"```(?:python)?\n(.*?)```", d.get("result", ""), re.S)
        r = run_tests(t, m.group(1) if m else d.get("result", ""))
        return t["id"], with_note, r["passed"] == r["total"], d.get("total_cost_usd", 0)
    except Exception:
        return t["id"], with_note, False, 0

jobs = [(t, w, i) for t in GAP for w in (False, True) for i in range(5)]
with ThreadPoolExecutor(16) as ex:
    res = list(ex.map(one, jobs))
out = {}
for tid, w, ok, c in res:
    o = out.setdefault(tid, {"spec_only_clean": 0, "with_note_clean": 0, "n": 5})
    o["with_note_clean" if w else "spec_only_clean"] += ok
out["_cost"] = round(sum(r[3] for r in res), 3)
json.dump(out, open("calibration_3c.json", "w"), indent=1)
for k, v in out.items():
    if k != "_cost": print(f"{k:12s} spec only clean {v['spec_only_clean']}/5   with note clean {v['with_note_clean']}/5")
print("cost", out["_cost"])
