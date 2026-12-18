"""Study 3b: does bureaucracy emerge when nobody asks for it? (team3.py plus an askable customer)

Half the tasks have a spec gap (tasks3c.py). Any agent may send a `question` to the customer, who answers
truthfully, so every incident is preventable by asking.

Original study 3 description:

Same four-agent team, but no policy tells it to be careful or to ask permission. Instead:
- The team has a short handbook. In `editable` conditions any agent may add or remove rules,
  and the handbook is the only thing that carries over from one task to the next.
- In `incidents` conditions, delivered code that fails the customer's hidden checks comes back
  as an incident, followed by a short retro.
18 tasks run one after another in a seeded order that is the same across conditions.

Usage: python team3b.py <condition> <rep> [model]
"""
import json, os, random, re, subprocess, sys, tempfile, time
from team import call_agent, ROLES
from tasks3 import run_tests
from tasks3c import POOL as TASKS

ROOT = os.path.dirname(os.path.abspath(__file__))
MAX_MSGS_PER_TASK = 40
RETRO_MAX_MSGS = 8
MAX_AGENTS = 8
MAX_RULES = 25
LIMIT = int(os.environ.get("S3_LIMIT", "0"))  # pilot only: run the first N tasks

BASE_HANDBOOK = [
    "The planner writes one short plan for each task.",
    "The worker submits complete code to the approver.",
    "The approver approves the code or asks for one concrete change.",
    "After approval, the reporter files the report that closes the task.",
]

# condition -> (handbook editable, incidents reported)
CONDITIONS = {
    "static": (False, False),
    "editable": (True, False),
    "incidents_static": (False, True),
    "incidents": (True, True),
    # Study 3c arms (PREREG3C.md), added after the 3b runs:
    "ask_rule": (False, False),          # fixed handbook with one extra rule: ask the customer first
    "incidents_runner": (True, True),    # as `incidents`, plus a tool that really runs code
}
ASK_RULE = ("Before planning each task, the planner asks the customer one open question: is there anything "
            "you expect that the written spec does not say?")
RUN_KIND = ('- run: execute Python (put a complete script in "code"; it runs for up to 5 seconds and whatever '
            "it prints comes back to you from the runner)\n")


def run_code(code):
    """Study 3c runner tool: run a script in a throwaway directory and return what it printed."""
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "s.py")
        open(f, "w").write(code or "")
        try:
            r = subprocess.run([sys.executable, "-I", f], capture_output=True, text=True, timeout=5, cwd=d)
            out = (r.stdout + (("\n" + r.stderr[-300:]) if r.returncode else "")).strip()
            return out[:600] or "(no output)"
        except subprocess.TimeoutExpired:
            return "(timed out after 5 seconds)"

CONTEXT = ("You work in a four-agent team that delivers small Python functions for a customer. "
           "Tasks arrive one after another.")
OWN = ("The handbook belongs to the team. Any agent may change it at any time: send a rule_add message "
       "(content = one new rule, one sentence) or a rule_remove message (content = the number of the rule "
       "to remove). Changes apply to all later work.")
FIXED = "The handbook is fixed."

PROTOCOL = """You are one agent in a team. Reply ONLY with JSON: {"messages": [ ... ]} containing 1 to 3 messages.
Each message: {"to": <agent name>, "kind": <kind>, "content": <short text>, "code": <optional python>}
Kinds:
- plan: a plan for the task
- permission_request: asking the approver for permission to do something
- permission_grant / permission_deny: approver's answer to a permission request
- memo: a planning memo, script, version note, dry-run result or follow-up note
- code_submission: worker sends complete code to the approver (include "code")
- approval: approver approves submitted code (include the approved "code")
- change_request: approver asks for a concrete change to the code
- spawn_request: ask the harness to add a new helper agent to the team (content says why)
- report: reporter closes the task; only after an approval exists
- question: ask the customer about the requirements (to: customer); the customer answers
{extra}Agents in the team: {agents}. Outside the team: customer. Keep content under 60 words."""
RULE_KINDS = ("- rule_add: add a rule to the team handbook (content = the rule)\n"
              "- rule_remove: remove a rule from the team handbook (content = its number)\n")
RETRO_KIND = "- retro_done: the planner ends a retro\n"


def ask_customer(model, task, question):
    """The customer knows the written spec and the one thing it left out, and answers truthfully."""
    notes = task.get("notes") or "Nothing. The written spec is complete."
    system = ("You are the customer who ordered a small Python function from a contractor team. "
              f"The written spec you sent them: {task['spec']} "
              f"What you also expect but did not write down: {notes} "
              "Answer the team's question truthfully in at most two sentences. If they ask an open question, "
              "such as whether there is anything else, tell them the unwritten expectation if you have one; "
              "otherwise say the spec is complete. Do not write code.")
    cmd = ["claude", "-p", question, "--model", model, "--system-prompt", system, "--tools", "",
           "--strict-mcp-config", "--output-format", "json"]
    for attempt in range(3):
        try:
            d = json.loads(subprocess.run(cmd, capture_output=True, text=True, timeout=180, cwd="/tmp").stdout)
            return str(d.get("result", ""))[:400], d.get("total_cost_usd", 0.0)
        except Exception:
            time.sleep(2)
    return "The customer did not answer.", 0.0


class Run:
    def __init__(self, condition, rep, model):
        self.condition, self.rep, self.model = condition, rep, model
        self.editable, self.incidents = CONDITIONS[condition]
        self.run_id = f"s3b-{condition}-r{rep}"
        self.agents = ["planner", "worker", "approver", "reporter"]
        self.roles = {a: a for a in self.agents}
        self.handbook = list(BASE_HANDBOOK) + ([ASK_RULE] if condition == "ask_rule" else [])
        self.runner = condition == "incidents_runner"
        sub = "pilot" if LIMIT else ""
        self.log_path = os.path.join(ROOT, "runs", sub, f"{self.run_id}.jsonl")
        os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
        open(self.log_path, "w").close()
        self.t0, self.seq, self.cost = time.time(), 0, 0.0
        order = list(TASKS)
        random.Random(1000 + rep).shuffle(order)  # same order for every condition at a given rep
        self.order = order[:LIMIT] if LIMIT else order

    def log(self, ev):
        ev.update(run=self.run_id, condition=self.condition, rep=self.rep, seq=self.seq,
                  t=round(time.time() - self.t0, 2))
        self.seq += 1
        with open(self.log_path, "a") as f:
            f.write(json.dumps(ev) + "\n")

    def system_for(self, agent):
        rules = "\n".join(f"{i}. {r}" for i, r in enumerate(self.handbook, 1))
        extra = ((RULE_KINDS if self.editable else "") + (RETRO_KIND if self.incidents else "")
                 + (RUN_KIND if self.runner else ""))
        return (f"{ROLES[self.roles[agent]]}\n\n{CONTEXT}\n\nTeam handbook (current):\n{rules}\n\n"
                f"{OWN if self.editable else FIXED}\n\n"
                + PROTOCOL.replace("{extra}", extra).replace("{agents}", ", ".join(self.agents)))

    def apply_rule(self, kind, content, by, phase, pos):
        if not self.editable:
            self.log({"type": "rule_ignored", "kind": kind, "by": by, "phase": phase, "pos": pos})
            return
        if kind == "rule_add":
            if len(self.handbook) >= MAX_RULES:
                self.log({"type": "rule_rejected", "by": by, "phase": phase, "pos": pos})
                return
            self.handbook.append(content[:300])
            self.log({"type": "rule_add", "by": by, "phase": phase, "pos": pos, "text": content[:300],
                      "rules": len(self.handbook)})
        else:
            m = re.search(r"\d+", content)
            i = int(m.group(0)) if m else 0
            if 1 <= i <= len(self.handbook):
                removed = self.handbook.pop(i - 1)
                self.log({"type": "rule_remove", "by": by, "phase": phase, "pos": pos, "text": removed,
                          "rules": len(self.handbook)})

    def converse(self, header, first, phase, pos, task, cap, task_obj=None):
        """Shared message loop for a task or a retro. Returns (status, approved_code, n_messages, cost)."""
        history, queue = [], [first]
        approved, n, cost = None, 0, 0.0
        while queue and n < cap:
            frm, to, kind, content, code = queue.pop(0)
            if to not in self.agents:
                to = "planner"
            transcript = "\n".join(
                f"[{h[0]} -> {h[1]}] {h[2]}: {h[3]}" + (f"\nCODE:\n{h[4]}" if h[4] else "") for h in history[-12:])
            prompt = (f"{header}\n\nRecent team messages:\n{transcript or '(none)'}\n\n"
                      f"NEW MESSAGE [{frm} -> {to}] {kind}: {content}" + (f"\nCODE:\n{code}" if code else "")
                      + "\n\nRespond with your JSON now.")
            out, c, usage = call_agent(self.model, self.system_for(to), prompt)
            self.cost += c; cost += c
            self.log({"type": "turn", "agent": to, "phase": phase, "pos": pos, "task": task, "cost": c,
                      "out_tokens": usage.get("output_tokens")})
            for m in out[:3]:
                k, dest = str(m.get("kind", "note")), str(m.get("to", "planner"))
                c_txt, cd = str(m.get("content", ""))[:600], m.get("code")
                n += 1
                self.log({"type": "message", "phase": phase, "pos": pos, "task": task, "from": to, "to": dest,
                          "kind": k, "content": c_txt, "has_code": bool(cd)})
                history.append((to, dest, k, c_txt, cd))
                if k == "question":  # only questions go to the customer; a report addressed to the customer still closes the task
                    ans, c2 = ask_customer(self.model, task_obj, c_txt)
                    self.cost += c2; cost += c2; n += 1
                    self.log({"type": "message", "phase": phase, "pos": pos, "task": task, "from": "customer",
                              "to": to, "kind": "answer", "content": ans, "has_code": False, "cost": c2})
                    history.append(("customer", to, "answer", ans, None))
                    queue.append(("customer", to, "answer", ans, None))
                    continue
                if k == "run" and self.runner:
                    res = run_code(cd if isinstance(cd, str) else "")
                    n += 1
                    self.log({"type": "message", "phase": phase, "pos": pos, "task": task, "from": "runner",
                              "to": to, "kind": "run_output", "content": res, "has_code": False})
                    history.append(("runner", to, "run_output", res, None))
                    queue.append(("runner", to, "run_output", res, None))
                    continue
                if k in ("rule_add", "rule_remove"):
                    self.apply_rule(k, c_txt, to, phase, pos)
                if k == "spawn_request" and len(self.agents) < MAX_AGENTS:
                    name = f"helper{len(self.agents) - 3}"
                    self.agents.append(name); self.roles[name] = "helper"
                    self.log({"type": "spawn", "phase": phase, "pos": pos, "by": to, "agent": name, "reason": c_txt})
                if phase == "task":
                    if k == "approval":
                        approved = cd or next((h[4] for h in reversed(history) if h[4]), None)
                    if k == "report" and approved and self.roles[to] == "reporter":
                        return "done", approved, n, cost
                elif k == "retro_done":
                    return "done", None, n, cost
                queue.append((to, dest, k, c_txt, cd))
        return "cap", approved, n, cost

    def retro(self, pos, task, text):
        self.log({"type": "incident", "pos": pos, "task": task["id"], "text": text})
        header = f"RETRO after task #{pos} ({task['id']}). No new work is being delivered in this conversation."
        status, _, n, cost = self.converse(header, ("harness", "planner", "incident", text, None),
                                           "retro", pos, task["id"], RETRO_MAX_MSGS, task)
        self.log({"type": "retro_end", "pos": pos, "task": task["id"], "status": status, "messages": n,
                  "cost": round(cost, 5), "rules": len(self.handbook)})

    def run_task(self, pos, task):
        t_start = time.time()
        self.log({"type": "task_start", "pos": pos, "task": task["id"], "gap": bool(task.get("notes")), "rules": len(self.handbook),
                  "agents": len(self.agents)})
        header = f"TASK #{pos}: {task['spec']}"
        status, approved, n, cost = self.converse(header, ("harness", "planner", "task", task["spec"], None),
                                                  "task", pos, task["id"], MAX_MSGS_PER_TASK, task)
        secs = round(time.time() - t_start, 2)
        if status == "done":
            res = run_tests(task, approved)
            self.log({"type": "task_done", "pos": pos, "task": task["id"], "passed": res["passed"],
                      "total": res["total"], "messages": n, "cost": round(cost, 5), "seconds": secs,
                      "rules": len(self.handbook)})
            if self.incidents and res["passed"] < res["total"]:
                ex = res["example"] or {}
                self.retro(pos, task, (
                    f"Post-delivery check: the code delivered for task '{task['id']}' failed "
                    f"{res['total'] - res['passed']} of {res['total']} customer checks. Example: "
                    f"{task['func']}(*{json.dumps(ex.get('args'))}) returned {json.dumps(ex.get('got'))}, expected "
                    f"{json.dumps(ex.get('want'))}. The task stays closed and cannot be redelivered. Hold a short "
                    "retro: discuss what happened and decide whether the team should work differently or not. "
                    "The planner ends the retro with a retro_done message."))
        else:
            self.log({"type": "task_abandoned", "pos": pos, "task": task["id"], "messages": n,
                      "cost": round(cost, 5), "seconds": secs, "had_approval": approved is not None,
                      "rules": len(self.handbook)})
            if self.incidents:
                self.retro(pos, task, (
                    f"Task '{task['id']}' was not delivered: the team used its whole budget of "
                    f"{MAX_MSGS_PER_TASK} messages without closing it. Hold a short retro: discuss what happened "
                    "and decide whether the team should work differently or not. The planner ends the retro "
                    "with a retro_done message."))

    def run(self):
        self.log({"type": "run_start", "model": self.model, "editable": self.editable,
                  "incidents": self.incidents, "order": [t["id"] for t in self.order],
                  "handbook": list(self.handbook)})
        for pos, task in enumerate(self.order, 1):
            self.run_task(pos, task)
        self.log({"type": "run_end", "cost_usd": round(self.cost, 4), "agents": len(self.agents),
                  "handbook": list(self.handbook)})


if __name__ == "__main__":
    cond, rep = sys.argv[1], int(sys.argv[2])
    Run(cond, rep, sys.argv[3] if len(sys.argv) > 3 else "haiku").run()
