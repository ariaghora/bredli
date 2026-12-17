# methods of a receiver whose static type is dict or tuple. The first four dict blocks are the former reject tests
# cont_dict_method_get / pop / setdefault / update (tests/reject, moved here), unchanged.
a = {"a": 1}
print(a.get("a"))
b = {"a": 1}
print(b.pop("a"))
c = {"a": 1}
print(c.setdefault("b", 2))
d = {"a": 1}
d.update({"b": 2})
print(d)

m: dict[str, int] = {"x": 1, "y": 2}
print(m.get("x"), m.get("z"), m.get("z", 7), m.get("x", 0) + 1)
print(m.setdefault("w", 9), m.setdefault("w", 10), m)
print(m.pop("w"), m.pop("w", -1), m.pop("nope", None), m)
m.update({"p": 1, "x": 5})
m.update([("q", 2), ("r", 3)])
print(m)
print(m.popitem(), m.popitem(), len(m))
k = m.copy()
k["new"] = 0
print(m, k)
m.clear()
print(m, len(m), k.keys(), list(k.values()))

inventory: dict[str, list[int]] = {}
for i in range(3):
    inventory.setdefault(["ann", "bob", "ann"][i], []).append(i)
print(inventory)

counts: dict[int, int] = {}
for v in [1, 2, 1, 3, 1, 2]:
    counts[v] = counts.get(v, 0) + 1
print(counts, counts.get(1), counts.pop(1), counts)

got: int = counts.get(2, 0)
print(got + 1)

t: tuple[int, int, int] = (1, 2, 2)
print(t.count(2), t.index(2), t.index(2, 2), t.count(9), t.index(1, 0, 1))
u = (1, "a", 2.5, None, True)
print(u.count(1), u.index("a"), u.index(None), u.count(True), ().count(1))
z: int = t.index(1) + t.count(2)
print(z)
