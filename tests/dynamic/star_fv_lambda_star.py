f = lambda *a: a
print(f(1, 2))
print(f())
print(f(*[1, 2, 3]))
g = lambda *a, **k: (a, sorted(k.items()))
print(g(1, x=2), g(), g(*[1], **{"y": 3}))
h = lambda a, *rest, k=0: (a, rest, k)
print(h(1), h(1, 2, 3, k=4))
