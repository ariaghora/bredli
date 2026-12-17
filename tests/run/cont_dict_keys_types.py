# dict keys of several types: 1, 1.0 and True are one key; None, tuples and nested tuples as keys
d = {"seed": "s", 1: "int"}
d[1.0] = "float"
d[True] = "bool"
print(d, len(d))
d[2.5] = "f"
d[None] = "none"
d["1"] = "str"
d[(1, 2)] = "tuple"
d[(1, (2, 3))] = "nested"
d[0] = "zero"
d[False] = "false"
d[0.0] = "zerof"
print(d)
print(d[1], d[(1, 2)], d[None], d[(1, (2, 3))], d[0])
print(1 in d, 1.0 in d, True in d, 2.5 in d, (1, 2) in d, (2, 1) in d, None in d, "1" in d)
for k in d:
    print(repr(k), type(k).__name__)
t: dict[tuple[int, int], int] = {}
for a in range(3):
    for b in range(3):
        t[(a, b)] = a * b
print(t[(2, 2)], len(t), (1, 1) in t)
