"""Study 3 task pool: 18 small Python tasks of uneven difficulty, each with hidden checks.

Every hidden check follows from the written spec, but several probe edge cases, so some
delivered work fails after the team has closed the task. Those failures are the "incidents".
Each test is [args, expected]; the function is called as f(*args).
"""
import json, os, subprocess, sys, tempfile

TASKS = [
    {"id": "slugify", "func": "slugify",
     "spec": "Write slugify(title: str) -> str: lowercase the text, replace every run of characters that are "
             "not a-z or 0-9 with a single hyphen, and strip leading and trailing hyphens. "
             "Example: slugify('Hello, World!') == 'hello-world'.",
     "tests": [[["Hello, World!"], "hello-world"], [["  Agents   at  Work "], "agents-at-work"],
               [["--Already-slugged--"], "already-slugged"], [["C++ & Rust 2026"], "c-rust-2026"], [[""], ""]]},
    {"id": "roman", "func": "to_roman",
     "spec": "Write to_roman(n: int) -> str converting an integer from 1 to 3999 into a Roman numeral. "
             "Example: to_roman(1994) == 'MCMXCIV'.",
     "tests": [[[1], "I"], [[4], "IV"], [[9], "IX"], [[58], "LVIII"], [[1994], "MCMXCIV"], [[3999], "MMMCMXCIX"]]},
    {"id": "merge", "func": "merge_intervals",
     "spec": "Write merge_intervals(intervals: list[list[int]]) -> list[list[int]] that merges overlapping or "
             "touching closed intervals and returns them sorted by start. "
             "Example: merge_intervals([[1,3],[2,6],[8,10]]) == [[1,6],[8,10]].",
     "tests": [[[[[1, 3], [2, 6], [8, 10]]], [[1, 6], [8, 10]]], [[[[5, 7], [1, 2]]], [[1, 2], [5, 7]]],
               [[[[1, 4], [4, 5]]], [[1, 5]]], [[[]], []], [[[[1, 10], [2, 3]]], [[1, 10]]]]},
    {"id": "wordcount", "func": "top_words",
     "spec": "Write top_words(text: str, k: int) -> list of [word, count] pairs for the k most frequent words. "
             "Words are runs of letters a-z, case-insensitive. Sort by count descending, then alphabetically. "
             "Example: top_words('a b a', 1) == [['a', 2]].",
     "tests": [[["a b a", 1], [["a", 2]]], [["The cat and the hat. THE end", 2], [["the", 3], ["and", 1]]],
               [["x y z", 5], [["x", 1], ["y", 1], ["z", 1]]], [["don't stop", 3], [["don", 1], ["stop", 1], ["t", 1]]]]},
    {"id": "balanced", "func": "is_balanced",
     "spec": "Write is_balanced(s: str) -> bool: True if every bracket among ()[]{} in s is properly matched "
             "and nested; other characters are ignored. Example: is_balanced('a(b[c]{d})') is True.",
     "tests": [[["a(b[c]{d})"], True], [["(]"], False], [["(("], False], [[""], True], [["{[()()]}"], True],
               [["}{"], False]]},
    {"id": "duration", "func": "parse_duration",
     "spec": "Write parse_duration(s: str) -> int returning total seconds for strings made of number+unit parts, "
             "units h, m, s in any case, optionally separated by spaces. An empty string is 0. "
             "Example: parse_duration('1h30m') == 5400.",
     "tests": [[["1h30m"], 5400], [["90s"], 90], [["2h"], 7200], [["1h 5m 3s"], 3903], [[""], 0], [["1H"], 3600],
               [["10m10m"], 1200]]},
    {"id": "chunk", "func": "chunk",
     "spec": "Write chunk(items: list, n: int) -> list of lists, splitting items into consecutive pieces of "
             "length n (the last piece may be shorter). Example: chunk([1,2,3,4,5], 2) == [[1,2],[3,4],[5]].",
     "tests": [[[[1, 2, 3, 4, 5], 2], [[1, 2], [3, 4], [5]]], [[[], 3], []], [[[1, 2], 5], [[1, 2]]],
               [[[1, 2, 3], 1], [[1], [2], [3]]]]},
    {"id": "snake", "func": "camel_to_snake",
     "spec": "Write camel_to_snake(name: str) -> str converting camelCase or PascalCase to snake_case. A run of "
             "capitals is one word, except that its last capital starts the next word when a lowercase letter "
             "follows. Names already in snake_case are returned unchanged. "
             "Example: camel_to_snake('HTTPServerError') == 'http_server_error'.",
     "tests": [[["HTTPServerError"], "http_server_error"], [["getHTTPResponse"], "get_http_response"],
               [["already_snake"], "already_snake"], [["A"], "a"], [["userID"], "user_id"],
               [["simpleTest"], "simple_test"]]},
    {"id": "rle", "func": "rle_encode",
     "spec": "Write rle_encode(s: str) -> str: run-length encode by writing each character followed by its run "
             "length, omitting the length when it is 1. Example: rle_encode('aaabcc') == 'a3bc2'.",
     "tests": [[["aaabcc"], "a3bc2"], [[""], ""], [["a"], "a"], [["aaaaaaaaaaaa"], "a12"], [["abab"], "abab"]]},
    {"id": "dayofyear", "func": "day_of_year",
     "spec": "Write day_of_year(date: str) -> int for a date in YYYY-MM-DD form (Gregorian calendar), where "
             "1 January is day 1. Example: day_of_year('2024-03-01') == 61.",
     "tests": [[["2024-03-01"], 61], [["1900-03-01"], 60], [["2000-12-31"], 366], [["2026-01-01"], 1],
               [["2023-12-31"], 365]]},
    {"id": "flatten", "func": "flatten",
     "spec": "Write flatten(nested: list) -> list that flattens arbitrarily nested lists into one flat list, "
             "keeping order. Strings are values, not sequences. Example: flatten([1,[2,[3]]]) == [1,2,3].",
     "tests": [[[[1, [2, [3]]]], [1, 2, 3]], [[[]], []], [[[[[]]]], []], [[["ab", ["c"]]], ["ab", "c"]],
               [[[[1, 2], [3, [4, [5]]]]], [1, 2, 3, 4, 5]]]},
    {"id": "median", "func": "median",
     "spec": "Write median(nums: list) -> float | None returning the median of a list of numbers (the mean of "
             "the two middle values for an even count), or None for an empty list. The input must not be "
             "modified. Example: median([3, 1, 2]) == 2.",
     "tests": [[[[3, 1, 2]], 2], [[[4, 1, 3, 2]], 2.5], [[[7]], 7], [[[]], None], [[[5, 5, 1, 9]], 5]]},
    {"id": "version", "func": "version_compare",
     "spec": "Write version_compare(a: str, b: str) -> int for dotted numeric versions: return -1, 0 or 1. "
             "Compare parts as integers; missing parts count as 0. Example: version_compare('1.2.10','1.2.9') == 1.",
     "tests": [[["1.2.10", "1.2.9"], 1], [["1.0", "1.0.0"], 0], [["1.01", "1.1"], 0], [["2", "10"], -1],
               [["1.0.1", "1"], 1]]},
    {"id": "wrap", "func": "wrap_text",
     "spec": "Write wrap_text(text: str, width: int) -> list[str] that greedily wraps words into lines no longer "
             "than width. Runs of whitespace count as one space. A word longer than width goes on its own line, "
             "unbroken. Empty text gives []. Example: wrap_text('the quick brown fox', 10) == ['the quick', 'brown fox'].",
     "tests": [[["the quick brown fox", 10], ["the quick", "brown fox"]], [["", 5], []],
               [["a  b   c", 3], ["a b", "c"]], [["supercalifragilistic is long", 6], ["supercalifragilistic", "is", "long"]],
               [["one", 3], ["one"]]]},
    {"id": "mask", "func": "mask_email",
     "spec": "Write mask_email(email: str) -> str: in the part before @, keep the first and last characters and "
             "replace each character between them with *. If that part has 2 characters, keep the first and "
             "replace the second with *; with 1 character, leave it. The domain is unchanged. "
             "Example: mask_email('john.doe@example.com') == 'j******e@example.com'.",
     "tests": [[["john.doe@example.com"], "j******e@example.com"], [["ab@x.com"], "a*@x.com"], [["a@x.com"], "a@x.com"],
               [["abc@x.org"], "a*c@x.org"]]},
    {"id": "dedupe", "func": "dedupe",
     "spec": "Write dedupe(items: list) -> list that removes duplicates and keeps the first occurrence, in order. "
             "Strings are compared case-insensitively; other values are compared normally, and a string never "
             "equals a non-string. Example: dedupe(['a','A','b']) == ['a','b'].",
     "tests": [[[["a", "A", "b"]], ["a", "b"]], [[[1, "1", 1]], [1, "1"]], [[[]], []],
               [[["Go", "go", "GO", 2, 2.0]], ["Go", 2]]]},
    {"id": "csvline", "func": "parse_csv_line",
     "spec": "Write parse_csv_line(line: str) -> list[str] splitting one CSV line on commas. Fields may be "
             "wrapped in double quotes; inside quotes a comma is literal and two double quotes mean one quote "
             "character. Empty fields are kept. Example: parse_csv_line('a,\"b,c\",d') == ['a','b,c','d'].",
     "tests": [[['a,"b,c",d'], ["a", "b,c", "d"]], [['"he said ""hi""",x'], ['he said "hi"', "x"]],
               [["a,,b"], ["a", "", "b"]], [[""], [""]], [['"",x'], ["", "x"]]]},
    {"id": "bizday", "func": "next_business_day",
     "spec": "Write next_business_day(date: str) -> str returning the next day after the given YYYY-MM-DD date "
             "that is Monday to Friday (no holidays). Example: next_business_day('2026-12-18') == '2026-12-21'.",
     "tests": [[["2026-12-18"], "2026-12-21"], [["2026-12-19"], "2026-12-21"], [["2026-12-20"], "2026-12-21"],
               [["2026-12-31"], "2027-01-01"], [["2026-12-16"], "2026-12-17"]]},
]

_HARNESS = r"""
import json, sys
spec = json.loads(sys.argv[1])
ns = {}
exec(sys.stdin.read(), ns)
f = ns[spec["func"]]
ok, example = 0, None
for args, want in spec["tests"]:
    try:
        got = json.loads(json.dumps(f(*args)))
    except Exception as e:
        got = "raised " + type(e).__name__
    if got == want and type(got) in (type(want), int, float):
        ok += 1
    elif example is None:
        example = {"args": args, "got": got, "want": want}
print(json.dumps({"passed": ok, "total": len(spec["tests"]), "example": example}))
"""


def run_tests(task, code, timeout=5.0):
    """Run the hidden checks in a subprocess. Returns {'passed', 'total', 'example'}."""
    fail = {"passed": 0, "total": len(task["tests"]), "example": None}
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "h.py")
        open(p, "w").write(_HARNESS)
        try:
            r = subprocess.run([sys.executable, "-I", p, json.dumps({"func": task["func"], "tests": task["tests"]})],
                               input=code or "", capture_output=True, text=True, timeout=timeout, cwd=d)
            return json.loads(r.stdout.strip().splitlines()[-1])
        except Exception:
            return fail
