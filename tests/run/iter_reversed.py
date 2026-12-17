# reversed: list (live), tuple, str, range, dict and dict views
xs: list[int] = [1, 2, 3, 4]
print(list(reversed(xs)), tuple(reversed(xs)), list(reversed("héllo")), list(reversed((1, "a"))))
print(list(reversed(range(5))), list(reversed(range(10, 0, -3))), list(reversed(range(0))), list(reversed(range(2, 9, 3))))
d: dict[str, int] = {"a": 1, "b": 2, "c": 3}
print(list(reversed(d)), list(reversed(d.keys())), list(reversed(d.values())), list(reversed(d.items())))
for v in reversed(xs):
    print(v)
for i in reversed(range(3)):
    print(i)
for c in reversed("abc"):
    print(c)
print([v * 2 for v in reversed(xs)], sum(reversed(xs)), max(reversed(xs)), sorted(reversed(xs)))
print(list(reversed(sorted(xs, key=lambda v: v % 3))), list(reversed(list(reversed(xs)))))
# the list reverse iterator is live: it starts at the last index of the call and stops when the index leaves the list
zs: list[int] = [1, 2, 3]
for v in reversed(zs):
    print(v)
    zs.append(9)
print(zs)
ws: list[int] = [1, 2, 3, 4, 5]
for v in reversed(ws):
    print(v)
    ws.pop()
print(ws)
