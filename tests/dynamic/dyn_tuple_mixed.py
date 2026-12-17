# tuples of mixed types: indexing and slicing, tuples as dict keys, comparison, functions returning tuples
def divmod2(a: int, b: int) -> tuple:
    return (a // b, a % b, "ok")


r = divmod2(17, 5)
print(r, r[0], r[1], r[2], len(r))
t = (1, "a", 2.5, None, [1, 2], (3, 4))
print(t, t[4], t[5][1], t[1:3], t[::-1])
t[4].append(3)
print(t)
u = t + ("end",)
print(u, len(u), u[-1])
seen = {}
for i in range(3):
    seen[(i, str(i))] = i * i
print(seen, seen[(2, "2")])
print((1, "a") == (1, "a"), (1, "a") < (1, "b"), (1, 2.0) == (1.0, 2), (None,) == (None,))
print(tuple([1, "x"]), tuple("ab"), tuple((i, i) for i in range(2)), list((1, 2, 3)))
