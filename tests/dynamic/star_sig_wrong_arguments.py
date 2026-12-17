def t(a, b):
    return a + b


def e(f, *a, **k):
    try:
        print(f(*a, **k))
    except TypeError as x:
        print("TypeError:", x)


e(t, 1)
e(t, 1, 2, 3)
e(t, 1, b=2)
e(t, 1, 2, c=3)
e(t, 1, a=3)


def g(a, b=1, /):
    return a


e(g, a=1)
e(g, 1, a=2, b=3)
e(g, 1, 2, 3)


def h(a, *, k, j):
    return a


e(h, 1)
e(h, 1, 2, k=1, j=2)
e(h, 1, k=1, j=2)
e(h)


def f2(a, /, b, *args, k, **kw):
    return a


e(f2, 1)
e(f2, 1, 2)
e(f2, 1, 2, k=1)


def bad(*x):
    return x


try:
    bad(*1)
except TypeError as x:
    print(x)
try:
    t(**1)
except TypeError as x:
    print(x)
try:
    t(**{1: 2})
except TypeError as x:
    print(x)
try:
    t(a=1, **{"a": 2})
except TypeError as x:
    print(x)
