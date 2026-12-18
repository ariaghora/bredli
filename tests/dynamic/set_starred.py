# Starred expressions in set displays: {*x}, {a, *b, *c, d}, evaluation order and errors.
UNIT_SYMBOL = {"px": 1, "fr": 2, "%": 3}
s0 = {*UNIT_SYMBOL}
print(sorted(s0), type(s0).__name__)

s1 = {*[1, 2], 3, *(2, 4), *"ab"}
print(sorted(str(x) for x in s1))

s2 = {*[]}
print(s2, len(s2), type(s2).__name__)

s3 = {1, *{2, 3}, 1}
print(sorted(s3))

# Evaluation order: incremental hashing matches CPython
log = []
def f(v):
    log.append(v)
    return v

try:
    _ = {f(1), *[[]], f(2)}
    print("UNEXPECTED")
except TypeError as e:
    print("unhashable:", type(e).__name__, log)

log.clear()
try:
    _ = {*123, f(2)}
    print("UNEXPECTED")
except TypeError as e:
    print("non-iter:", type(e).__name__, log)
