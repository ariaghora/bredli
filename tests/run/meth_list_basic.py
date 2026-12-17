# methods of a receiver whose static type is list. The first six blocks are the former reject tests cont_list_method_extend /
# insert / pop / remove / sort and val_list_sort (tests/reject, moved here), unchanged.
a = [1, 2]
a.extend([3])
print(a)
b = [1, 2]
b.insert(0, 9)
print(b)
c = [1, 2, 3]
print(c.pop())
d = [1, 2]
d.remove(1)
print(d)
e = [3, 1, 2]
e.sort()
print(e)
values = [3, 1, 2]
values.sort()
print(values)

xs: list[int] = [5, 3, 8, 1, 9, 2]
xs.sort()
print(xs)
xs.sort(reverse=True)
print(xs)
xs.sort(key=lambda v: v % 3)
print(xs)
xs.sort(key=lambda v: -v, reverse=True)
print(xs)
xs.reverse()
print(xs, xs.index(xs[2]), xs.index(xs[2], 2), xs.count(9), xs.count(7))
xs.insert(2, 100)
xs.insert(-1, 200)
xs.insert(99, 300)
xs.insert(-99, 400)
print(xs)
print(xs.pop(), xs.pop(0), xs.pop(-2), xs.pop(1), xs)
xs.extend([7, 8, 7])
xs.extend((7, 8))
print(xs)
xs.remove(8)
xs.remove(7)
print(xs)
ys = xs.copy()
ys.append(-1)
print(xs, ys, len(ys), len(xs.copy()))
ys.clear()
print(ys, len(ys))

# stability of sort with keys and reverse (equal keys keep their order; reverse keeps the original order of equal keys)
names: list[str] = ["bob", "al", "christine", "dee", "ed", "frank"]
names.sort(key=lambda w: len(w))
print(names)
names.sort(key=lambda w: len(w), reverse=True)
print(names)
names.sort(key=lambda w: w[-1])
print(names)
names.sort()
print(names)
names.sort(reverse=True)
print(names)

pairs: list[tuple[int, str]] = [(2, "b"), (1, "z"), (2, "a"), (1, "y")]
pairs.sort()
print(pairs)
pairs.sort(key=lambda p: p[1])
print(pairs)
pairs.sort(key=lambda p: p[0], reverse=True)
print(pairs)

nested: list[list[int]] = [[3, 1], [2], [], [1, 5, 0]]
nested.sort()
print(nested)
nested.sort(key=lambda x: len(x))
print(nested)

fl: list[float] = [2.5, -1.0, 3.25, 0.0]
fl.sort()
print(fl)

calls: list[int] = []


def trace(v: int) -> int:
    calls.append(v)
    return -v


tr: list[int] = [3, 1, 2]
tr.sort(key=trace)
print(tr, calls)
one: list[int] = [7]
one.sort(key=trace)
empty: list[int] = []
empty.sort(key=trace)
print(one, empty, calls)


def total(items: list[int]) -> int:
    items.sort()
    items.reverse()
    return items[0] * 100 + items.index(1) + items.count(1)


print(total([4, 1, 7, 1]))
idx: int = xs.index(7)
top = xs.pop()
print(idx, top, len(xs))
