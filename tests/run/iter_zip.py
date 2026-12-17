# zip: any number of iterables, stops at the shortest, strict=, live lists, nesting, eager consumers
a: list[int] = [1, 2, 3]
b: list[str] = ["x", "y"]
empty: list[int] = []
print(list(zip(a, b)))
for p in zip(a, b, "abcd"):
    print(p)
print(list(zip()), list(zip(a)), list(zip(a, empty, b)), list(zip(empty)))
print(len(list(zip(range(5), range(3)))), tuple(zip(a, a)))
print([p[0] + p[1] for p in zip(a, range(10, 20))])
print(sum(p[0] * p[1] for p in zip(a, a)))
print(sorted(zip(b, a)), max(zip(a, b)), min(zip(a, b)))
print(list(zip(a, zip(b, a))), list(zip(enumerate(a), reversed(a))))
print(list(zip(a, b, strict=False)), list(zip(a, a, strict=True)))
print(list(zip("ab", (1, 2), {5: 6, 7: 8})))
w: list[int] = [1, 2]
for q in zip(w, w):
    if len(w) < 5:
        w.append(0)
    print(q)
print(w)
