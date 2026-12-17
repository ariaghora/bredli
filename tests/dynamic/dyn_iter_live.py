# the loops over enumerate / zip / reversed see a list that the body changes, like CPython
xs = [1, 2, 3]
for p in enumerate(xs):
    if len(xs) < 6:
        xs.append(p[1] * 10)
print(xs)
ys = [1, 2]
for p in zip(ys, ys):
    if len(ys) < 5:
        ys.append(0)
    print(p)
zs = [1, 2, 3]
for v in reversed(zs):
    print(v)
    zs.append(9)
print(zs)
ws = [1, 2, 3, 4]
for v in reversed(ws):
    print(v)
    ws.pop()
print(ws)
ds = {"a": 1, "b": 2, "c": 3}
print([k for k in reversed(ds)], [p for p in enumerate(ds.items())])
vs = [5, 6]
print([p for p in zip(vs, vs[::-1])], vs)
for i in enumerate(vs):
    vs = [9]
    print(i)
print(vs)
