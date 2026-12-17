# list comprehensions: filters, several for clauses, nesting, over str/list/dict/range, scoping, evaluation order
squares = [i * i for i in range(10)]
evens = [i for i in range(20) if i % 2 == 0]
both = [i for i in range(30) if i % 2 == 0 if i % 3 == 0]
print(squares, evens, both)
pairs = [(a, b) for a in range(3) for b in range(a, 3)]
print(pairs)
words = ["apple", "fig", "banana", "kiwi"]
print([w.upper() for w in words if len(w) > 3], [len(w) for w in words])
print([c for c in "héllo"], [ord(c) for c in "abc"], [c + c for c in "xyz" if c != "y"])
grid = [[r * 3 + c for c in range(3)] for r in range(3)]
print(grid, [row[1] for row in grid], [grid[i][i] for i in range(3)])
d = {"a": 1, "b": 2, "c": 3}
print([k for k in d], [d[k] * 10 for k in d], [v for v in d.values()], [k + str(v) for k in d for v in [1, 2]])
x = 100
print([x * 2 for x in range(3)], x)
print([x for x in range(3) if x], [n for n in [0, 1, 2, "", "a"] if n])
print(sum([i for i in range(5)]), len([i for i in range(100) if i % 7 == 0]))
nested = [[j for j in range(i)] for i in range(5)]
print(nested)
log: list[int] = []


def note(v: int) -> int:
    log.append(v)
    return v


res = [note(a) * 10 + note(b) for a in range(2) for b in range(2) if note(a + b) >= 0]
print(res, log)
empty: list[int] = []
print([e for e in empty], [1 for _ in range(3)], [[] for _ in range(2)])
