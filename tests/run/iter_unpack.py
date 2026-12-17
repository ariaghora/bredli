# enumerate / zip / sorted with tuple-unpacking targets
xs: list[int] = [30, 10, 20]
names: list[str] = ["a", "b", "c", "d"]
for i, x in enumerate(xs):
    print(i, x)
for n, x in zip(names, xs):
    print(n, x)
print([(i, x) for i, x in enumerate(xs, 1)])
print([n * x for n, x in zip(names, xs)])
for i, (n, x) in enumerate(zip(names, xs)):
    print(i, n, x)
for k, (i, x) in zip("ab", enumerate(xs, 7)):
    print(k, i, x)
total = 0
for i, x in enumerate(xs):
    total += i * x
print(total, sorted((x, i) for i, x in enumerate(xs)), max((x, i) for i, x in enumerate(xs)))
print(sum(i * x for i, x in enumerate(xs, 1)), [i for i, _ in enumerate(names)])
for a, b in sorted(zip(xs, names), reverse=True):
    print(a, b)
for i, c in enumerate(reversed("abc")):
    print(i, c)
