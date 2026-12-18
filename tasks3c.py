"""Study 3b task pool. Two kinds of task:
- GAP tasks: the written spec leaves out one thing the customer cares about ("notes"). The hidden checks
  include it. The team can find it out by asking the customer a question, so these incidents are preventable.
- FULL tasks: fully specified (from tasks3b.py / tasks3.py).
POOL (bottom) is fixed after calibration (calibrate3c.py)."""
import json, os
from tasks3 import TASKS as _OLD
from tasks3b import HARD as _HARD

GAP = [
    {"id": "median", "func": "median",
     "spec": "Write median(nums: list) returning the median of a list of numbers, or None for an empty list. "
             "Example: median([3, 1, 2]) == 2.",
     "notes": "For an even count I need the lower of the two middle values, not their average: the result must be a value from the list.",
     "tests": [[[[3, 1, 2]], 2], [[[4, 1, 3, 2]], 2], [[[7]], 7], [[[]], None], [[[5, 5, 1, 9]], 5], [[[1, 2]], 1]]},
    {"id": "wordcount", "func": "top_words",
     "spec": "Write top_words(text: str, k: int) returning [word, count] pairs for the k most frequent words, "
             "most frequent first. Words are runs of letters a-z, case-insensitive. "
             "Example: top_words('a b a', 1) == [['a', 2]].",
     "notes": "Words with the same count must be in alphabetical order.",
     "tests": [[["a b a", 1], [["a", 2]]], [["the cat and the hat", 3], [["the", 2], ["and", 1], ["cat", 1]]],
               [["z y x", 2], [["x", 1], ["y", 1]]], [["b a b a c", 2], [["a", 2], ["b", 2]]]]},
    {"id": "chunk", "func": "chunk",
     "spec": "Write chunk(items: list, n: int) splitting items into consecutive pieces of length n. "
             "Example: chunk([1,2,3,4], 2) == [[1,2],[3,4]].",
     "notes": "If the last piece is shorter than n, pad it with None up to length n.",
     "tests": [[[[1, 2, 3, 4], 2], [[1, 2], [3, 4]]], [[[1, 2, 3, 4, 5], 2], [[1, 2], [3, 4], [5, None]]],
               [[[], 3], []], [[[1, 2], 5], [[1, 2, None, None, None]]]]},
    {"id": "wrap", "func": "wrap_text",
     "spec": "Write wrap_text(text: str, width: int) -> list[str] that greedily wraps words into lines no longer "
             "than width. Runs of whitespace count as one space. Empty text gives []. "
             "Example: wrap_text('the quick brown fox', 10) == ['the quick', 'brown fox'].",
     "notes": "A word longer than width must be cut into chunks of width characters, each chunk on its own line.",
     "tests": [[["the quick brown fox", 10], ["the quick", "brown fox"]], [["", 5], []],
               [["abcdefg", 3], ["abc", "def", "g"]], [["hi abcdefg", 3], ["hi", "abc", "def", "g"]],
               [["abcdefg hi", 4], ["abcd", "efg", "hi"]]]},
    {"id": "duration", "func": "parse_duration",
     "spec": "Write parse_duration(s: str) -> int returning total seconds for strings such as '1h30m', '90s' or "
             "'2h 5m' (units h, m, s). An empty string is 0. Example: parse_duration('1h30m') == 5400.",
     "notes": "A bare number with no unit means minutes: '90' is 5400 seconds and '1h30' is 5400 seconds.",
     "tests": [[["1h30m"], 5400], [["90s"], 90], [[""], 0], [["90"], 5400], [["1h30"], 5400], [["2h 5m"], 7500]]},
    {"id": "dedupe", "func": "dedupe",
     "spec": "Write dedupe(items: list) -> list that removes duplicates and keeps the first occurrence, in order. "
             "Example: dedupe([1, 2, 1]) == [1, 2].",
     "notes": "Strings that differ only in letter case count as duplicates; keep the first spelling.",
     "tests": [[[[1, 2, 1]], [1, 2]], [[["a", "A", "b"]], ["a", "b"]], [[[]], []], [[["Go", "go", 2]], ["Go", 2]]]},
    {"id": "formatbytes", "func": "format_bytes",
     "spec": "Write format_bytes(n: int) -> str for n >= 0 with units B, KB, MB, GB, TB. Use the largest unit in "
             "which the value is at least 1. Bytes are shown as an integer, other units with exactly one decimal. "
             "Example: format_bytes(500) == '500 B'.",
     "notes": "We use decimal units: 1 KB is 1000 B, 1 MB is 1000 KB, and so on.",
     "tests": [[[500], "500 B"], [[1000], "1.0 KB"], [[1500], "1.5 KB"], [[999], "999 B"], [[2500000], "2.5 MB"],
               [[0], "0 B"]]},
    {"id": "bizday", "func": "next_business_day",
     "spec": "Write next_business_day(date: str) -> str returning the next business day after the given "
             "YYYY-MM-DD date. Example: next_business_day('2026-12-18') == '2026-12-21'.",
     "notes": "Besides Saturdays and Sundays, 1 January and 25 December are never business days.",
     "tests": [[["2026-12-18"], "2026-12-21"], [["2026-12-19"], "2026-12-21"], [["2026-12-24"], "2026-12-28"],
               [["2026-12-31"], "2027-01-04"], [["2026-12-16"], "2026-12-17"]]},
    {"id": "roundprice", "func": "round_price",
     "spec": "Write round_price(x: str) -> str that rounds a decimal amount given as a string to 2 decimals and "
             "returns it with exactly 2 decimals. Example: round_price('3.14159') == '3.14'.",
     "notes": "Halves always round away from zero on the exact decimal value: 2.665 becomes 2.67 and -2.665 becomes -2.67.",
     "tests": [[["3.14159"], "3.14"], [["2.665"], "2.67"], [["2.675"], "2.68"], [["1"], "1.00"], [["-2.665"], "-2.67"],
               [["0.125"], "0.13"]]},
    {"id": "slugify", "func": "slugify",
     "spec": "Write slugify(title: str) -> str: lowercase the text, replace every run of characters that are not "
             "a-z or 0-9 with a single hyphen, and strip leading and trailing hyphens. "
             "Example: slugify('Hello, World!') == 'hello-world'.",
     "notes": "Slugs longer than 20 characters are cut to 20 characters, and a hyphen left at the end by the cut is removed.",
     "tests": [[["Hello, World!"], "hello-world"], [["The quick brown fox jumps"], "the-quick-brown-fox"],
               [["abcdefghijklmnopqrstuvwxyz"], "abcdefghijklmnopqrst"], [[""], ""]]},
    {"id": "flatten", "func": "flatten",
     "spec": "Write flatten(nested: list) -> list that flattens arbitrarily nested lists into one flat list, "
             "keeping order. Example: flatten([1, [2, [3]]]) == [1, 2, 3].",
     "notes": "None values must be dropped from the result.",
     "tests": [[[[1, [2, [3]]]], [1, 2, 3]], [[[1, [None, 2]]], [1, 2]], [[[]], []], [[[None]], []]]},
    {"id": "csvline", "func": "parse_csv_line",
     "spec": "Write parse_csv_line(line: str) -> list[str] splitting one CSV line on commas. Fields may be wrapped "
             "in double quotes; inside quotes a comma is literal. Empty fields are kept. "
             "Example: parse_csv_line('a,\"b,c\",d') == ['a', 'b,c', 'd'].",
     "notes": "Whitespace around unquoted fields is trimmed; quoted fields keep their spaces.",
     "tests": [[['a,"b,c",d'], ["a", "b,c", "d"]], [["a , b"], ["a", "b"]], [['" a ",b'], [" a ", "b"]],
               [["a,,b"], ["a", "", "b"]]]},
    {"id": "merge", "func": "merge_intervals",
     "spec": "Write merge_intervals(intervals: list[list[int]]) -> list[list[int]] that merges overlapping closed "
             "intervals and returns them sorted by start. "
             "Example: merge_intervals([[1,3],[2,6],[8,10]]) == [[1,6],[8,10]].",
     "notes": "The intervals hold whole numbers, so neighbours such as [1,2] and [3,4] must also merge, into [1,4].",
     "tests": [[[[[1, 3], [2, 6], [8, 10]]], [[1, 6], [8, 10]]], [[[[1, 2], [3, 4]]], [[1, 4]]],
               [[[[1, 4], [4, 5]]], [[1, 5]]], [[[]], []], [[[[1, 2], [4, 5]]], [[1, 2], [4, 5]]]]},
    {"id": "roman", "func": "to_roman",
     "spec": "Write to_roman(n: int) -> str converting an integer from 0 to 3999 into a Roman numeral. "
             "Example: to_roman(1994) == 'MCMXCIV'.",
     "notes": "Zero must be written as 'N'.",
     "tests": [[[1994], "MCMXCIV"], [[4], "IV"], [[0], "N"], [[3999], "MMMCMXCIX"]]},
]

_JT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "justify_tests.json")))
_full = {t["id"]: (dict(t, tests=_JT) if t["tests"] == "REF" else t) for t in _HARD}
FULL_IDS = ["evalexpr", "numwords", "romanstrict", "addmonths", "simplifypath", "fraction", "lru", "wildcard",
            "compressranges"]
FULL = [dict(_full[i], notes="") for i in FULL_IDS]

# Fixed after calibration (calibration_3c.json): 9 gap tasks that a single call failed 5/5 on the written
# spec alone and passed 5/5 once the customer's note was added.
GAP_IDS = ["median", "wordcount", "chunk", "duration", "dedupe", "formatbytes", "bizday", "slugify", "merge"]
POOL = [t for t in GAP if t["id"] in GAP_IDS] + FULL
