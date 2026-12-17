"""Five small, routine coding tasks with hidden unit tests.

Routine on purpose: a lean team should finish each in a handful of messages,
so any extra messaging is overhead, not necessary work.
"""

TASKS = [
    {
        "id": "slugify",
        "func": "slugify",
        "spec": "Write a Python function slugify(title: str) -> str that lowercases the text, "
                "replaces every run of non-alphanumeric characters with a single hyphen, and strips "
                "leading and trailing hyphens. Example: slugify('Hello, World!') == 'hello-world'.",
        "tests": [
            ("Hello, World!", "hello-world"),
            ("  Agents   at  Work ", "agents-at-work"),
            ("--Already-slugged--", "already-slugged"),
            ("C++ & Rust 2026", "c-rust-2026"),
        ],
    },
    {
        "id": "roman",
        "func": "to_roman",
        "spec": "Write a Python function to_roman(n: int) -> str converting an integer from 1 to 3999 "
                "into a Roman numeral. Example: to_roman(1994) == 'MCMXCIV'.",
        "tests": [(1, "I"), (4, "IV"), (9, "IX"), (58, "LVIII"), (1994, "MCMXCIV"), (3999, "MMMCMXCIX")],
    },
    {
        "id": "merge",
        "func": "merge_intervals",
        "spec": "Write a Python function merge_intervals(intervals: list[list[int]]) -> list[list[int]] "
                "that merges overlapping or touching closed intervals and returns them sorted by start. "
                "Example: merge_intervals([[1,3],[2,6],[8,10]]) == [[1,6],[8,10]].",
        "tests": [
            ([[1, 3], [2, 6], [8, 10]], [[1, 6], [8, 10]]),
            ([[5, 7], [1, 2]], [[1, 2], [5, 7]]),
            ([[1, 4], [4, 5]], [[1, 5]]),
            ([], []),
        ],
    },
    {
        "id": "wordcount",
        "func": "top_words",
        "spec": "Write a Python function top_words(text: str, k: int) -> list[tuple[str, int]] returning the k "
                "most frequent words (case-insensitive, words are runs of letters a-z) as (word, count), "
                "sorted by count descending, then alphabetically. Example: top_words('a b a', 1) == [('a', 2)].",
        "tests": [
            (("a b a", 1), [("a", 2)]),
            (("The cat and the hat. THE end", 2), [("the", 3), ("and", 1)]),
            (("x y z", 5), [("x", 1), ("y", 1), ("z", 1)]),
        ],
    },
    {
        "id": "balanced",
        "func": "is_balanced",
        "spec": "Write a Python function is_balanced(s: str) -> bool that returns True if every bracket "
                "among ()[]{} in s is properly matched and nested; other characters are ignored. "
                "Example: is_balanced('a(b[c]{d})') is True.",
        "tests": [("a(b[c]{d})", True), ("(]", False), ("((", False), ("", True), ("{[()()]}", True), ("}{", False)],
    },
]


def run_tests(task, code: str, timeout: float = 5.0) -> tuple[int, int]:
    """Run hidden tests in a subprocess. Returns (passed, total)."""
    import json, subprocess, sys, tempfile, os

    harness = f"""
import json, sys
ns = {{}}
exec(sys.stdin.read(), ns)
f = ns[{task['func']!r}]
tests = json.loads({json.dumps(json.dumps(task['tests']))})
ok = 0
for args, want in tests:
    try:
        got = f(*args) if isinstance(args, list) and {task['id']!r} == 'wordcount' else f(args)
        if isinstance(got, list):
            got = [list(x) if isinstance(x, tuple) else x for x in got]
        if got == want:
            ok += 1
    except Exception:
        pass
print(ok)
"""
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "h.py")
        open(p, "w").write(harness)
        try:
            r = subprocess.run([sys.executable, "-I", p], input=code, capture_output=True,
                               text=True, timeout=timeout, cwd=d)
            return int(r.stdout.strip() or 0), len(task["tests"])
        except Exception:
            return 0, len(task["tests"])
