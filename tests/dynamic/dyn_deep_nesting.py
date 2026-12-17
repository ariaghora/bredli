# containers nested far deeper than 1000 levels: CPython 3.15 compares, prints and hashes them (its limit is ~65000, C stack based), canopy must too
def build(n):
    a = []
    for _ in range(n):
        a = [a]
    return a


def build_t(n):
    t = ()
    for _ in range(n):
        t = (t,)
    return t


for depth in (5, 999, 1001, 1100, 5000):
    x = build(depth)
    y = build(depth)
    print(depth, len(x), x == y, x != y, len(repr(x)), len(str(y)))
    print(x < build(depth + 1), build(depth + 1) > y, x <= y, [x] == [y])
    t = build_t(depth)
    print(t == build_t(depth), len(repr(t)), {t: 1}[build_t(depth)])
d = {}
z = d
for _ in range(3000):
    z["k"] = {}
    z = z["k"]
print(len(repr(d)), d == d)
