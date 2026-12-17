# `for i, x in enumerate(...)` / `for a, b in zip(...)` bind the targets straight from the iterator (one reused buffer):
# the bound values must never alias between steps, and break / continue / live lists / subscript targets must behave as before
xs: list[str] = ["a", "b", "c"]
ys: list[int] = [10, 20, 30]
zs: list[float] = [0.5, 1.5, 2.5]
rows: list[tuple[int, str]] = []
for i, s in enumerate(xs, 1):
    rows.append((i, s))
print(rows)
pairs: list[list[int]] = []
for a, b in zip(ys, ys[1:]):
    pairs.append([a, b])
print(pairs)
tri: list[tuple[str, int, float]] = []
for s2, y, z in zip(xs, ys, zs):
    if y == 20:
        continue
    tri.append((s2, y, z))
    if y == 30:
        break
print(tri)
store: dict[str, int] = {}
out: list[int] = [0, 0, 0]
for out[1], k in zip(ys, xs):
    store[k] = out[1]
print(store, out)
nested: list[tuple[int, int, str]] = []
for n, (u, v) in enumerate(zip(ys, xs)):
    nested.append((n, u, v))
print(nested)
w: list[int] = [1, 2]
seen: list[tuple[int, int]] = []
for j, e in enumerate(w):
    if len(w) < 5:
        w.append(j * 10)
    seen.append((j, e))
print(seen, w)
empty: list[int] = []
for q, r in enumerate(empty):
    print("never", q, r)
for q2, r2 in zip(empty, ys):
    print("never", q2, r2)
total = 0
for c1, c2 in zip(range(5), range(10, 20)):
    total += c1 * c2
print(total)


def first_big(vals: list[int], limit: int) -> int:
    for idx, val in enumerate(vals):
        if val > limit:
            return idx * 1000 + val
    return -1


print(first_big(ys, 15), first_big(ys, 99))
for left, right in zip("abc", [1, 2, 3, 4]):
    print(left, right)
for m, ch in enumerate("héllo", start=-2):
    print(m, ch)
for key, val2 in enumerate({"x": 1, "y": 2}):
    print(key, val2)
