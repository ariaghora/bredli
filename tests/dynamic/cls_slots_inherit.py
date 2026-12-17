class P:
    __slots__ = ("a", "b")
    def __init__(self, a, b):
        self.a = a
        self.b = b
p = P(1, 2)
print(p.a, p.b)
try:
    p.c = 3
except AttributeError as e:
    print(e)
try:
    print(p.__dict__)
except AttributeError as e:
    print(e)
print(P.__slots__, hasattr(p, "c"), hasattr(p, "__dict__"))
class Q(P):
    __slots__ = ("c",)
q = Q(1, 2)
q.c = 3
print(q.a, q.b, q.c)
try:
    q.d = 1
except AttributeError as e:
    print(e)
class R(P):
    pass
r = R(1, 2)
r.zz = 5
print(r.zz)
class S:
    __slots__ = "only"
    def __init__(self):
        self.only = 9
print(S().only)
for n in ("a", "b"):
    print(n, getattr(p, n))
del p.a
try:
    p.a
except AttributeError as e:
    print(e)
class WithDict:
    __slots__ = ("x", "__dict__")
w = WithDict()
w.x = 1
w.y = 2
print(w.x, w.y)


class Counter:
    __slots__ = ("n",)
    def __init__(self):
        self.n = 0
    def inc(self):
        self.n += 1
        return self
c = Counter()
for _ in range(5):
    c.inc()
print(c.n, isinstance(c, Counter), type(c).__name__)
class Child(Counter):
    __slots__ = ()
ch = Child()
ch.inc().inc()
print(ch.n)
try:
    ch.other = 1
except AttributeError as e:
    print(e)
