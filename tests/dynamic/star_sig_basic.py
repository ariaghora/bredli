def f(a, b=2, *args, k=5, **kw):
    return (a, b, args, k, kw)


print(f(1))
print(f(1, 2, 3, 4))
print(f(1, k=9, z=3))
print(f(1, 2, 3, x=1, y=2))


def g(*args):
    return len(args)


print(g(), g(1), g(1, 2, 3))


def h(**kw):
    return sorted(kw.keys())


print(h(), h(a=1, b=2))


def p(a, b, /, c):
    return a + b + c


print(p(1, 2, 3), p(1, 2, c=3))
xs = [1, 2, 3]
d = {"k": 7, "z": 1}
print(f(*xs))
print(f(*xs, **d))
print(f(0, *xs, x=1, **d))
print(p(*xs))
print(p(1, *[2], **{"c": 4}))
k = f
print(k(1, 2, 3, q=1))
print(k(*xs, **d))
