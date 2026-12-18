# Differential test: structural pattern matching (match / case, PEP 634)
# inside exec/compile, including soft keywords, guards, bindings, and inside generators.
import types

ns = {}
exec("""
# Soft keywords must remain usable as ordinary identifiers
match = 40
case = 2
soft_sum = match + case

class Color:
    RED = 'r'
    BLUE = 'b'

class Point:
    __match_args__ = ('x', 'y')
    def __init__(self, x, y):
        self.x = x
        self.y = y

def classify(v):
    match v:
        case None:
            return 'none'
        case True:
            return 'true'
        case False:
            return 'false'
        case 0 | 1 as bit:
            return f'bit:{bit}'
        case -5:
            return 'neg5'
        case Color.RED:
            return 'red'
        case str(s) if len(s) > 3:
            return f'long_str:{s}'
        case int(n) if n > 100:
            return f'big_int:{n}'
        case [a, *mid, b]:
            return f'seq:{a}:{mid}:{b}'
        case {'type': 'user', 'name': name, **rest}:
            return f'user:{name}:{sorted(rest.items())}'
        case Point(0, 0):
            return 'origin'
        case Point(x, y) if x == y:
            return f'diag:{x}'
        case Point(x=px, y=py):
            return f'pt:{px},{py}'
        case _:
            return f'other:{v!r}'

def check_bindings():
    k = 'orig'
    match [1, 3]:
        case [k, 2]:
            pass
    after_pat_fail = k
    match [1, 2]:
        case [k, 2] if k > 10:
            pass
    after_guard_fail = k
    return after_pat_fail, after_guard_fail

def gen_match(items):
    for it in items:
        match it:
            case ('add', a, b):
                yield a + b
            case ('mul', *xs):
                p = 1
                for v in xs:
                    p *= v
                yield p
            case {'val': v} if v > 0:
                yield f'pos:{v}'
            case _:
                yield 'skip'

samples = [
    None, True, False, 0, 1, -5, 'r', 'hello', 'hi', 250,
    [10, 20, 30, 40], (7, 8), range(3),
    {'type': 'user', 'name': 'Ada', 'role': 'admin', 'lvl': 9},
    Point(0, 0), Point(5, 5), Point(3, 4), 99,
]
results = [classify(s) for s in samples]
""", ns)

print("soft:", ns["soft_sum"])
for r in ns["results"]:
    print("case:", r)
print("bindings:", ns["check_bindings"]())
print("gen_match:", list(ns["gen_match"]([("add", 2, 3), ("mul", 2, 3, 4), {"val": 9}, {"val": -1}, "x"])))

# Compiled reusable match code object
co = compile("match v:\n    case [x, y]:\n        out = x + y\n    case _:\n        out = -1\n", "m.py", "exec")
d = {"v": [11, 22]}
exec(co, d)
print("code_match:", d["out"], co.co_filename, isinstance(co, types.CodeType))

# Pattern syntax errors
for label, bad in [
    ("dup_name", "match x:\n    case [a, a]:\n        pass\n"),
    ("or_mismatch", "match x:\n    case a | b:\n        pass\n"),
    ("multi_star", "match x:\n    case [*a, *b]:\n        pass\n"),
    ("dstar_wild", "match x:\n    case {**_}:\n        pass\n"),
    ("as_wild", "match x:\n    case a as _:\n        pass\n"),
]:
    try:
        compile(bad, "<m>", "exec")
        print("UNEXPECTED_OK:", label)
    except SyntaxError:
        print("SyntaxError OK:", label)
