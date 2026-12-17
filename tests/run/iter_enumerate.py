# enumerate: start (positional and keyword), over list / str / tuple / dict / range, nested, in comprehensions and eager consumers
xs: list[int] = [30, 10, 20]
empty: list[int] = []
for p in enumerate(xs):
    print(p[0], p[1])
for p in enumerate(xs, 1):
    print(p)
for p in enumerate(xs, start=-5):
    print(p[0] + p[1])
print(list(enumerate("héé")), list(enumerate(empty)))
print(tuple(enumerate((7, 8), 100)), list(enumerate(xs, 4611686018427387904)))
d: dict[str, int] = {"a": 1, "b": 2}
print(list(enumerate(d)), list(enumerate(d.values())), list(enumerate(d.items())))
print(list(enumerate(range(3, 6))), list(enumerate(range(10, 0, -4), 2)))
print([p[0] * p[1] for p in enumerate(xs)])
print([(p[0], c) for p in enumerate(xs) for c in "ab" if p[0] < 2])
print(sum(p[0] for p in enumerate(xs)), max(enumerate(xs)), min(enumerate(xs)))
print(sorted(enumerate(xs), key=lambda p: p[1]))
print(list(enumerate(enumerate("ab"))))
# a list that grows during the loop is iterated live, like CPython
ys: list[int] = [1, 2, 3]
for p in enumerate(ys):
    if len(ys) < 7:
        ys.append(p[1] * 10)
print(ys)
# break / continue / else-free early exit and the loop variable after the loop
for p in enumerate(xs):
    if p[0] == 0:
        continue
    if p[0] == 2:
        break
    print("body", p)
print(p)
