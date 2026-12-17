# enumerate / zip / sorted / reversed / min / max key= over values of every kind, in untyped functions (specialised copies)
def pairs(a, b):
    out = []
    for p in zip(a, b):
        out.append(p)
    return out


def numbered(a, start):
    out = []
    for p in enumerate(a, start):
        out.append(p[0] * 10 + p[1])
    return out


def backwards(x):
    return list(reversed(x))


def by_second(v):
    return sorted(v, key=lambda t: t[1], reverse=True)


def biggest(v, f):
    return max(v, key=f), min(v, key=f)


print(pairs([1, 2, 3], "xy"), pairs((1.5, 2), [True, None]), pairs({1: 2}, (3,)), pairs([[1], [2]], [1, 2]))
print(numbered([1, 2, 3], 2), numbered((1.5, 2), True), numbered("ab" * 0, 0), numbered([1], -1))
print(backwards([1, "a", 2.5]), backwards("héé"), backwards((1, 2)), backwards({"k": 1, "j": 2}), backwards([[1], 2]))
print(by_second([(1, "a"), (2, "c"), (3, "b")]), by_second([[1, 3], [2, 2], [3, 3]]))
print(biggest([1, -5, 3], lambda v: v * v), biggest(["bb", "a"], lambda s: len(s)), biggest([[1], [2, 3]], lambda q: len(q)))
vals = [3, "a", 2.5, None, [1], True]
print([x for x in vals if x is not None and x != "a" and x != [1]])
print(sorted([3, 1.5, True, 2]), sorted(["b", "a"]), sorted([[2], [1, 5], [1]]), sorted([(2, "b"), (2, "a")]))
print(sorted([3, 1, 2], reverse=1), sorted([3, 1, 2], reverse=0), sorted([3, 1, 2], key=None, reverse=True))
print(sorted(vals[:1] + vals[2:3]), min(vals[:1], default=0), max([], default=vals[1]))
print(sorted(sorted(["b", "a", "c"]), reverse=True), sorted([1, 2, 3], key=lambda v: "x" * v, reverse=True))
print(list(zip(vals, vals[1:], vals[2:])), list(enumerate(vals, 1))[:2], list(reversed(vals))[:2])
print(min(enumerate(["z", "a"]), key=lambda p: p[1]), max(zip([1, 2], ["b", "a"]), key=lambda p: p[1]))
