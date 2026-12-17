def f(a, b=1, /, c=2, *, d):
    return (a, b, c, d)


def t(fn, *a, **k):
    try:
        print(fn(*a, **k))
    except TypeError as e:
        print("TypeError", e)


t(f, 1, d=1)
t(f, 1, 2, 3, d=1)
t(f, 1, 2, 3, 4, d=1)
t(f, 1)
t(f, d=1)
t(f, 1, a=2, d=1)
t(f, 1, d=1, d2=1)
t(f, 1, d=1, c=5)


def g(*args, **kw):
    return (args, sorted(kw.items()))


t(g)
t(g, 1, 2, a=1, b=2)
try:
    g(**{"a": 1}, **{"a": 2})
except TypeError as e:
    print("TypeError", e)
try:
    g(*5)
except TypeError as e:
    print("TypeError", e)
try:
    g(**5)
except TypeError as e:
    print("TypeError", e)
print(g(*"abc"), g(*(1, 2)), g(*list(range(3))))
print(g(*[1], *[2], 3, *[4]))
print(g(**{"a": 1}, b=2))
