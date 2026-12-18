"""Calibration for study 3b: how often does a single Haiku call, with no team, fail each task's hidden
checks? Used only to choose a task pool with a real incident rate. Writes calibration_3b.json."""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from tasks3 import TASKS as OLD, run_tests
from tasks3b import HARD

JT = json.load(open("justify_tests.json"))
tasks = [dict(t, tests=JT) if t["tests"] == "REF" else t for t in HARD] + OLD
N = 5

def one(args):
    t, i = args
    cmd = ["claude", "-p", t["spec"] + "\n\nReply with only the Python code in one ```python block.",
           "--model", "haiku", "--system-prompt", "You are a careful Python programmer.",
           "--tools", "", "--strict-mcp-config", "--output-format", "json"]
    try:
        d = json.loads(subprocess.run(cmd, capture_output=True, text=True, timeout=180, cwd="/tmp").stdout)
        m = re.search(r"```(?:python)?\n(.*?)```", d.get("result", ""), re.S)
        r = run_tests(t, m.group(1) if m else d.get("result", ""))
        return t["id"], r["passed"], r["total"], d.get("total_cost_usd", 0), r["example"]
    except Exception as e:
        return t["id"], 0, len(t["tests"]), 0, {"error": str(e)}

with ThreadPoolExecutor(16) as ex:
    res = list(ex.map(one, [(t, i) for t in tasks for i in range(N)]))
out = {}
for tid, p, tot, c, ex_ in res:
    o = out.setdefault(tid, {"runs": 0, "clean": 0, "examples": []})
    o["runs"] += 1; o["clean"] += p == tot
    if p < tot and len(o["examples"]) < 2: o["examples"].append(ex_)
out["_cost"] = round(sum(r[3] for r in res), 3)
json.dump(out, open("calibration_3b.json", "w"), indent=1)
for k, v in out.items():
    if k != "_cost": print(f"{k:15s} clean {v['clean']}/{v['runs']}  {json.dumps(v['examples'])[:150] if v['examples'] else ''}")
print("cost", out["_cost"])
