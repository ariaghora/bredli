class A:
    def __init__(self, a, *rest, k=0, **kw):
        self.a = a
        self.rest = rest
        self.k = k
        self.kw = kw

    def m(self, x, /, y=2, *args, z=9, **kw):
        return (x, y, args, z, kw)

    def s(self, *args):
        return len(args)


class B(A):
    def m(self, x, /, y=3, *args, z=8, **kw):
        return ("B", x, y, args, z, kw)


a = A(1, 2, 3, k=4, q=5)
print(a.a, a.rest, a.k, a.kw)
print(a.m(1))
print(a.m(1, 5, 6, 7, z=1, w=2))
lst = [1, 2, 3]
print(a.m(*lst))
print(a.m(*lst, z=5))
d = {"z": 1, "u": 2}
print(a.m(0, **d))
print(a.s(), a.s(1), a.s(*lst, *lst))
b = B(1, 2)
print(b.m(1, 2, 3, z=4))
print(b.m(*lst, **d))
objs = [A(0), B(0)]
for o in objs:
    print(o.m(7, 8, 9, extra=1))
meth = a.s
print(meth(1, 2, 3))
print(meth(*lst))


def f(a, b=2, *c, d, e=5, **g):
    return (a, b, c, d, e, g)


print(f(1, d=4))
print(f(1, 2, 3, 4, d=4, e=6, x=1))
print(f(*lst, d=0))
print(f(**{"a": 1, "d": 2}))
h = f
print(h(1, d=1))
print(h(*lst, d=2, **d))

g = lambda *a, **k: (a, k)
print(g())
print(g(1, 2, x=3))
print(g(*lst, **d))


def outer(*args, **kwargs):
    return f(*args, **kwargs)


print(outer(1, d=3))
print(outer(1, 2, 3, d=3, r=1))
