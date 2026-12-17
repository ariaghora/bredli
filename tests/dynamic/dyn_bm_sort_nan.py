# list.sort() with NaN: the order depends on CPython's run detection (lists shorter than 64 elements follow it exactly)
class K:
    def sort(self) -> int:
        return 0


nan = float('nan')
cases = [[3, nan, 1], [nan, 3, 1], [3, 1, nan], [1, nan, 3, 2], [2, 3, nan, 1], [nan, 2, 1, nan, 0], [5, 4, 3, nan, 2, 1], [1, 2, nan, 3, 0],
         [nan, nan], [2.0, nan, 1.0, nan, 3.0, 0.5, nan], [1, 1, 1, nan, 0, 0], [4, 3, 2, 1, nan, 0], [nan, 1, 2, 3, 4, 0]]
for c in cases:
    c.sort()
    print(c)
mixed = [[0.5, 3, nan, 2, nan, 1.5, 7, nan, 0, 9, 8, 6, 5, 4, nan, 12, 11, 10, 13, nan] * 2]
for m in mixed:
    m.sort()
    print(m)
