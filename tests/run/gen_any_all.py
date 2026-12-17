# any / all over every kind of iterable, with early exit
xs: list[int] = [0, 0, 3, 0]
print(any(xs), all(xs), any([]), all([]))
print(any(x > 2 for x in xs), all(x < 3 for x in xs), any(x > 5 for x in xs), all(x >= 0 for x in xs))
print(any(""), all(""), any("a"), all("ab"), any(range(0)), any(range(3)), all(range(3)), all(range(1, 3)))
print(any((0, 0)), all((1, 2)), any({}), any({0: 1}), all({1: 0}))
print(any(i > 1 for i, x in enumerate(xs)), all(a == b for a, b in zip(xs, xs)), any(s for s in ["", ""]))
print(any(x for x in [0.0, 0.5]), all(x for x in [1.5, 0.0]), any(x for x in [None, 0]))
flag = len(xs) > 2
print(flag and any(x == 3 for x in xs), (not flag) or all(x == 0 for x in xs))
print(any(any(y > 2 for y in [x, x + 1]) for x in xs), all(all(y >= 0 for y in range(x + 1)) for x in xs))
print(any(c.isdigit() for c in "ab3"), all(c.isalpha() for c in "ab3"))
total = 0
for k in range(3):
    if any(k == j for j in range(k + 1)):
        total += k
print(total)
values: list[int] = [1, 2, 3]
print(any(v == len(values) for v in values), all(isinstance(v, int) for v in values))
print(any(xs) == (True), type(any(xs)).__name__)
