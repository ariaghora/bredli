# tuple targets in for loops
pairs = [(1, "a"), (2, "b"), (3, "c")]
for n, s in pairs:
    print(n, s)
d = {"x": 1, "y": 2}
for k, v in d.items():
    print(k, v)
for (a, b), c in [((1, 2), 3), ((4, 5), 6)]:
    print(a, b, c)
for first, *rest in [[1, 2, 3], [4], [5, 6]]:
    print(first, rest)
for i, ch in [(0, "q"), (1, "r")]:
    print(i, ch)
print(i, ch)
total = 0
for a, b in [(1, 2), (3, 4)]:
    if a == 1:
        continue
    total += a * b
print(total)
for p, q in [["a", "b"], ["c", "d"]]:
    print(p + q)


def f(xs: list[tuple[int, int]]) -> int:
    t = 0
    for a, b in xs:
        t += a * b
    return t


print(f([(1, 2), (3, 4)]))


class Cell:
    def __init__(self) -> None:
        self.lo = 0
        self.hi = 0


cell = Cell()
for cell.lo, cell.hi in [(1, 2), (3, 4)]:
    pass
print(cell.lo, cell.hi)
grid = [[1, 2], [3, 4]]
for row in grid:
    for x, y in [(row[0], row[1])]:
        print(x + y)
