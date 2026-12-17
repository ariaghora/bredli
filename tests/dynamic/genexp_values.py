def f(xs, k):
    g = (x * k for x in xs if x % 2 == 0)
    return g

n = 4
g = (i * i for i in range(n))
n = 10
print(list(g))
print(next(f([1, 2, 3, 4], 3)))
print(sum(f(list(range(5)), 2)))
for v in (c.upper() for c in 'abc'):
    print(v)
print(list(f([2, 4], 10)))
print(sorted(set(f([2, 4, 2], 1))))
h = (a + b for a in range(2) for b in range(3) if a != b)
print(list(h), list(h))
print(','.join(str(z) for z in range(3)))
def first(it):
    return next(it)
print(first(x for x in 'qrs'))
print(max(x for x in [3, 9, 2]), any(x > 5 for x in [1, 2]))
print(type(g).__name__)
