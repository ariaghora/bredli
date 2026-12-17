# tuple targets in comprehensions and generator expressions
pairs = [(1, "a"), (2, "b"), (3, "c")]
print([n for n, s in pairs])
print([s * n for n, s in pairs if n != 2])
d = {"x": 1, "y": 2}
print([k + str(v) for k, v in d.items()])
print([a + b + c for (a, b), c in [((1, 2), 3), ((4, 5), 6)]])
print([(f, r) for f, *r in [[1, 2, 3], [4], [5, 6]]])
print([x * y for x, y in [(1, 2), (3, 4)] if x + y > 3])
print(sum(a * b for a, b in [(1, 2), (3, 4)]))
no_pairs: list[tuple[int, int]] = []
print([1 for a, b in no_pairs])
print([(i, j) for i in range(3) for j, k in [(i * 2, 0)]])
print(max(len(s) for n, s in pairs))
