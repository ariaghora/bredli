# generator expressions as the only argument of sum, list and tuple, with filters
print(sum(i * i for i in range(10)))
print(sum(i for i in range(100) if i % 3 == 0 or i % 5 == 0))
print(sum(x * 0.5 for x in range(5)))
print(sum(1 for c in "hello world" if c == "o"))
xs = [3, 1, 4, 1, 5]
print(sum(x for x in xs), sum(xs), sum(x * x for x in xs if x > 1))
print(list(c for c in "abc"), tuple(i * 2 for i in range(4)), list(x + 1 for x in xs))
print(sum(len(w) for w in ["a", "bb", "ccc"]), sum(True for _ in xs))
empty: list[int] = []
print(sum(empty), sum([1.5, 2.5]), sum([True, True, False]), sum((1, 2, 3)), sum([1, 2.5]))
print(sum(x for x in empty), list(x for x in empty), tuple(x for x in empty))
print(sum(i * j for i in range(4) for j in range(i)))
