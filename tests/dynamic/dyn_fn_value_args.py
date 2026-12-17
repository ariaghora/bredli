# arguments that come out of containers (type Value) mixed with statically typed arguments
def both(a, b):
    return a + b


def first(x):
    return x[0]


vals = [1, 2.5, "s", [1], (2,)]
print(both(vals[0], vals[0]), both(vals[1], 1), both(vals[2], "t"), both(vals[3], [9]))
print(both(1, 2), both("a", "b"))
print(first(vals[3]), first(vals[4]), first(vals[2]), first([7, 8]), first("xyz"))
for v in vals:
    print(type(v).__name__, repr(v))
