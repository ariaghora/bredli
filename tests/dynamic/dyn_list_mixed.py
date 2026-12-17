# lists holding values of different types, no annotation: indexing, slicing, append, repr, in, equality, nested lists
xs = [1, "two", 3.0, None, True, [5, 6], (7, 8), {"k": 9}]
print(xs)
print(len(xs), xs[0], xs[1], xs[-1], xs[5][1], xs[6][0], xs[7]["k"])
print(xs[1:4], xs[::3], xs[::-1][:2])
xs.append("more")
xs.append([1, [2]])
print(len(xs), xs[-1], xs[-2])
print(1 in xs, "two" in xs, 3 in xs, [5, 6] in xs, (7, 8) in xs, None in xs, "zz" in xs, 2 in xs)
for it in xs:
    print(repr(it), type(it).__name__, isinstance(it, int), isinstance(it, (list, tuple)))
xs[0] = "one"
xs[2] = [3.0]
xs[-1][0] = "first"
print(xs[0], xs[2], xs[-1])
print(xs == xs[:], xs[:2] == ["one", "two"], xs[:1] < ["p"])
