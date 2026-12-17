class C:
    def __init__(self, a, b=0, **kw):
        self.a = a
        self.b = b
        self.kw = kw

    def m(self, x, y=1):
        return (self.a, self.b, x, y)

    @staticmethod
    def s(a, b=3):
        return (a, b)

    @classmethod
    def c(cls, a, b=4):
        return (cls.__name__, a, b)


d = {'a': 1, 'b': 2}
c = C(**d)
print(c.a, c.b)
print(c.m(**{'x': 5}))
print(c.m(1, **{'y': 5}))
print(C(1, z=2).kw, C(*[1, 2], **{'q': 3}).kw)


def call(fn, *args, **kw):
    return fn(*args, **kw)


print(call(c.m, 1), call(c.m, 1, y=5), call(C.s, 1), call(C.c, 1, b=0), call(C.m, c, 9))
print(call(C, 3, z=4).kw)


class P:
    def __init__(self, it=None, /, **kw):
        self.d = {}
        self.update(it, **kw)

    def update(self, it=None, /, **kw):
        if it:
            self.d.update(it)
        self.d.update(kw)

    def replace(self, /, **kw):
        return P(self.d, **kw)

    def forward(self, *args):
        self.update(*args)

    def go(self):
        self.update(1 and {'go': 1}, **{'z': 2})


p = P({'a': 1}, b=2)
print(p.d, p.replace(c=3).d)
p.forward({'f': 0})
p.go()
print(p.d)


class Q:
    def __init__(self, base: int) -> None:
        self.base = base

    def add(self, x: int, y: int = 0, *more: int, scale: int = 1) -> int:
        return (self.base + x + y + sum(more)) * scale

    def go(self, args: list[int], kw: dict[str, int]) -> int:
        return self.add(*args, **kw)

    def go2(self) -> int:
        return self.add(1, *[2, 3], scale=2)


q = Q(10)
print(q.go([1, 2, 3], {'scale': 2}))
print(q.go([1], {}))
print(q.go2())


def use(p: Q) -> int:
    return p.add(*[1, 1], **{'scale': 3})


print(use(q))


class Base:
    def hello(self, name, punct='!'):
        return 'hello ' + name + punct


class Sub(Base):
    def hello(self, *a, **k):
        return super().hello(*a, **k) + '?'

    def twice(self, *a, **k):
        return [self.hello(*a, **k), self.hello(*a, **k)]


s = Sub()
print(s.twice('x'), s.twice('y', punct='.'), s.twice(**{'name': 'z'}))
for args in ((), (1, 2, 3)):
    try:
        s.twice(*args)
    except TypeError as e:
        print(e)


class Init(Base):
    def __init__(self, *args, **kw):
        self.args = args
        self.kw = kw


class Child(Init):
    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        self.child = True


ch = Child(1, 2, z=3)
print(ch.args, ch.kw, ch.child)
ch2 = Child(*[1, 2], **{'q': 1})
print(ch2.args, ch2.kw)
