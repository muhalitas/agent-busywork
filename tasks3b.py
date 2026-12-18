"""Study 3b candidate tasks: harder, edge-heavy functions whose hidden checks all follow from the spec.
Calibrated in calibrate3b.py; the final pool is POOL in this file (written after calibration)."""
HARD = [
    {"id": "evalexpr", "func": "eval_expr",
     "spec": "Write eval_expr(s: str) -> int evaluating an arithmetic expression with integers, + - * /, "
             "parentheses and unary minus (which may repeat). Spaces may appear anywhere. / is integer division "
             "that truncates toward zero. Do not use eval. Example: eval_expr('2+3*4') == 14.",
     "tests": [[["2+3*4"], 14], [["-(2+3)*-2"], 10], [["7/-2"], -3], [["2-3-4"], -5], [["8/3/2"], 1], [[" ( 1 ) "], 1],
               [["--3"], 3], [["2*-3"], -6], [["-7/2"], -3], [["10-2*3+4/2"], 6]]},
    {"id": "numwords", "func": "number_to_words",
     "spec": "Write number_to_words(n: int) -> str for 0 <= n <= 999999 in lowercase English, words separated by "
             "single spaces, a hyphen between tens and ones (twenty-one), and no 'and'. "
             "Example: number_to_words(101) == 'one hundred one'.",
     "tests": [[[0], "zero"], [[7], "seven"], [[13], "thirteen"], [[21], "twenty-one"], [[40], "forty"],
               [[100], "one hundred"], [[101], "one hundred one"], [[999], "nine hundred ninety-nine"],
               [[1000], "one thousand"], [[110019], "one hundred ten thousand nineteen"], [[20000], "twenty thousand"],
               [[999999], "nine hundred ninety-nine thousand nine hundred ninety-nine"]]},
    {"id": "justify", "func": "justify",
     "spec": "Write justify(words: list[str], width: int) -> list[str] doing full text justification: pack as many "
             "words per line as fit greedily; pad every line to exactly width; distribute extra spaces between "
             "words as evenly as possible with the left gaps getting the extra ones; a line with one word and the "
             "last line are left-justified. No words gives []. "
             "Example: justify(['a','b','c'], 3) == ['a b', 'c  '].",
     "tests": "REF"},
    {"id": "romanstrict", "func": "from_roman",
     "spec": "Write from_roman(s: str) -> int | None returning the value of a Roman numeral, or None unless s is "
             "exactly the canonical uppercase numeral of a number from 1 to 3999. "
             "Example: from_roman('MCMXCIV') == 1994 and from_roman('IIII') is None.",
     "tests": [[["MCMXCIV"], 1994], [["IIII"], None], [["IC"], None], [[""], None], [["VX"], None], [["MMMM"], None],
               [["iv"], None], [["XLII"], 42], [["IXI"], None], [["MMMCMXCIX"], 3999], [["IVI"], None]]},
    {"id": "addmonths", "func": "add_months",
     "spec": "Write add_months(date: str, n: int) -> str adding n months (n may be negative) to a YYYY-MM-DD date. "
             "If the day does not exist in the target month, use that month's last day. "
             "Example: add_months('2024-01-31', 1) == '2024-02-29'.",
     "tests": [[["2024-01-31", 1], "2024-02-29"], [["2023-01-31", 1], "2023-02-28"], [["2024-03-31", -1], "2024-02-29"],
               [["2023-11-30", 3], "2024-02-29"], [["2024-02-29", 12], "2025-02-28"], [["2024-05-15", -5], "2023-12-15"],
               [["2024-12-31", 0], "2024-12-31"], [["2024-01-15", -13], "2022-12-15"]]},
    {"id": "simplifypath", "func": "simplify_path",
     "spec": "Write simplify_path(p: str) -> str normalizing a Unix path: collapse repeated slashes, drop '.' "
             "segments, and resolve each '..' against the previous segment. In an absolute path a '..' at the root "
             "is dropped. In a relative path leading '..' segments that cannot be resolved are kept. No trailing "
             "slash except for the root '/'. A relative path that becomes empty is '.'. "
             "Example: simplify_path('/a/./b/../../c/') == '/c'.",
     "tests": [[["/a/./b/../../c/"], "/c"], [["/../"], "/"], [["a/b/../c"], "a/c"], [["../x"], "../x"], [[""], "."],
               [["a/.."], "."], [["a/../../b"], "../b"], [["//a//b/"], "/a/b"], [["../../"], "../.."], [["./"], "."]]},
    {"id": "formatbytes", "func": "format_bytes",
     "spec": "Write format_bytes(n: int) -> str for n >= 0 with units B, KB, MB, GB, TB (factor 1024). Use the "
             "largest unit in which the value is at least 1. Bytes are shown as an integer; other units with "
             "exactly one decimal, rounded half up. Example: format_bytes(1536) == '1.5 KB'.",
     "tests": [[[0], "0 B"], [[1023], "1023 B"], [[1024], "1.0 KB"], [[1536], "1.5 KB"], [[1048575], "1024.0 KB"],
               [[1048576], "1.0 MB"], [[5497558138880000], "5000.0 TB"], [[1280], "1.3 KB"], [[1075], "1.0 KB"],
               [[2816], "2.8 KB"]]},
    {"id": "parseranges", "func": "parse_range_list",
     "spec": "Write parse_range_list(s: str) -> list[int] parsing a comma-separated list of integers and inclusive "
             "ranges 'a-b' into a sorted list of unique integers. Numbers may be negative, spaces are ignored, a "
             "reversed range such as '5-3' means the same as '3-5', and an empty string gives []. "
             "Example: parse_range_list('1-3,5') == [1, 2, 3, 5].",
     "tests": [[["1-3,5,7-9"], [1, 2, 3, 5, 7, 8, 9]], [[""], []], [["5-3"], [3, 4, 5]], [["-3--1"], [-3, -2, -1]],
               [[" 4 , 2 - 3 "], [2, 3, 4]], [["-2-1"], [-2, -1, 0, 1]], [["3,3,1-2"], [1, 2, 3]], [["-5"], [-5]],
               [["1--1"], [-1, 0, 1]]]},
    {"id": "compressranges", "func": "compress_ranges",
     "spec": "Write compress_ranges(nums: list[int]) -> str. Take the sorted unique values; write each run of 3 or "
             "more consecutive integers as 'a-b' and every other value on its own, all joined by commas. An empty "
             "list gives ''. Example: compress_ranges([1,2,3,5,7,8]) == '1-3,5,7,8'.",
     "tests": [[[[1, 2, 3, 5, 7, 8]], "1-3,5,7,8"], [[[]], ""], [[[3, 2, 1, 1]], "1-3"], [[[-3, -2, -1, 1]], "-3--1,1"],
               [[[5]], "5"], [[[1, 2, 4, 5, 6, 8, 9]], "1,2,4-6,8,9"], [[[10, 9, 8, 7, 1]], "1,7-10"]]},
    {"id": "fraction", "func": "fraction_to_decimal",
     "spec": "Write fraction_to_decimal(n: int, d: int) -> str giving the exact decimal expansion of n/d (d != 0), "
             "with the repeating part in parentheses, a leading '-' for negative values, and no decimal point for "
             "integers. Example: fraction_to_decimal(1, 6) == '0.1(6)'.",
     "tests": [[[1, 3], "0.(3)"], [[1, 6], "0.1(6)"], [[0, -5], "0"], [[22, 7], "3.(142857)"], [[-50, 8], "-6.25"],
               [[1, -3], "-0.(3)"], [[4, 2], "2"], [[1, 333], "0.(003)"], [[-1, -4], "0.25"], [[7, -12], "-0.58(3)"]]},
    {"id": "ipv4", "func": "is_valid_ipv4",
     "spec": "Write is_valid_ipv4(s: str) -> bool: True only if s is exactly four parts separated by dots, each "
             "part a number 0-255 written with the ASCII digits 0-9 and no leading zeros (except '0' itself). No "
             "spaces, signs or any other characters anywhere. Example: is_valid_ipv4('1.2.3.4') is True.",
     "tests": [[["1.2.3.4"], True], [["01.2.3.4"], False], [["1.2.3"], False], [["256.1.1.1"], False],
               [[" 1.2.3.4"], False], [["1.2.3.4."], False], [["0.0.0.0"], True], [["+1.2.3.4"], False],
               [["1.2.3.4\n"], False], [["1.2.3.\u0664"], False], [["255.255.255.255"], True], [["1..3.4"], False]]},
    {"id": "titlecase", "func": "title_case",
     "spec": "Write title_case(s: str) -> str. Split on whitespace and join with single spaces. Capitalize the "
             "first letter of each word and lowercase the rest, except: the words a, an, the, of, in, and, or stay "
             "lowercase unless first or last; a word of 2 or more letters that is entirely uppercase is left "
             "unchanged; each part of a hyphenated word is capitalized. "
             "Example: title_case('the lord of the rings') == 'The Lord of the Rings'.",
     "tests": [[["the lord of the rings"], "The Lord of the Rings"], [["a tale of two cities"], "A Tale of Two Cities"],
               [["what is it made of"], "What Is It Made Of"], [["NASA and the moon"], "NASA and the Moon"],
               [["state-of-the-art design"], "State-Of-The-Art Design"], [["  hello   world "], "Hello World"], [[""], ""],
               [["i am OK"], "I Am OK"], [["wAR aNd pEACE"], "War and Peace"]]},
    {"id": "halfeven", "func": "round_half_even",
     "spec": "Write round_half_even(x: str, places: int) -> str rounding the decimal number in x to `places` "
             "decimals with round-half-to-even on the exact decimal value (not on binary floats). The result has "
             "exactly `places` decimals (no decimal point when places is 0) and never shows a negative zero. "
             "Example: round_half_even('2.675', 2) == '2.68'.",
     "tests": [[["2.5", 0], "2"], [["3.5", 0], "4"], [["-2.5", 0], "-2"], [["1.005", 2], "1.00"], [["0.125", 2], "0.12"],
               [["2.675", 2], "2.68"], [["1.0", 2], "1.00"], [["-0.004", 2], "0.00"], [["0.135", 2], "0.14"],
               [["-0.5", 0], "0"], [["123", 1], "123.0"]]},
    {"id": "wildcard", "func": "wildcard_match",
     "spec": "Write wildcard_match(pattern: str, s: str) -> bool. ? matches exactly one character, * matches any "
             "sequence including the empty one, and a backslash makes the next character literal. Every other "
             "character, including [ and ], matches only itself. The pattern must match the whole string. "
             "Example: wildcard_match('a*c', 'abc') is True.",
     "tests": [[["a*c", "abc"], True], [["a*c", "ac"], True], [["a?c", "ac"], False], [["a\\*c", "a*c"], True],
               [["a\\*c", "abc"], False], [["*", ""], True], [["", ""], True], [["", "a"], False], [["a**b", "ab"], True],
               [["\\\\", "\\"], True], [["*a*b*", "xxaxxbxx"], True], [["?*", ""], False], [["a\\?", "a?"], True],
               [["a\\?", "ab"], False], [["[a]", "a"], False], [["[a]", "[a]"], True]]},
    {"id": "lru", "func": "lru_trace",
     "spec": "Write lru_trace(capacity: int, ops: list) -> list simulating an LRU cache. Each op is ['put', k, v] or "
             "['get', k]. Return the results of the gets in order (-1 for a missing key). Both get and put mark "
             "the key as most recently used; putting an existing key updates it without evicting; with capacity 0 "
             "nothing is stored. Example: lru_trace(1, [['put',1,1],['get',1]]) == [1].",
     "tests": [[[2, [["put", 1, 1], ["put", 2, 2], ["get", 1], ["put", 3, 3], ["get", 2], ["put", 4, 4], ["get", 1],
                     ["get", 3], ["get", 4]]], [1, -1, -1, 3, 4]],
               [[0, [["put", 1, 1], ["get", 1]]], [-1]],
               [[1, [["put", 1, 1], ["put", 1, 2], ["get", 1], ["put", 2, 3], ["get", 1], ["get", 2]]], [2, -1, 3]],
               [[2, [["put", 1, 1], ["put", 2, 2], ["put", 1, 10], ["put", 3, 3], ["get", 2], ["get", 1]]], [-1, 10]],
               [[2, [["get", 5]]], [-1]]]},
    {"id": "humanize", "func": "humanize_duration",
     "spec": "Write humanize_duration(seconds: int) -> str for seconds >= 0 using years (365 days), days, hours, "
             "minutes and seconds. Skip zero units, pluralize with 's', join components with ', ' and put ' and ' "
             "before the last one. 0 gives 'now'. Example: humanize_duration(62) == '1 minute and 2 seconds'.",
     "tests": [[[0], "now"], [[1], "1 second"], [[62], "1 minute and 2 seconds"],
               [[3662], "1 hour, 1 minute and 2 seconds"], [[31536000], "1 year"],
               [[31626061], "1 year, 1 day, 1 hour, 1 minute and 1 second"], [[120], "2 minutes"],
               [[172805], "2 days and 5 seconds"]]},
]
