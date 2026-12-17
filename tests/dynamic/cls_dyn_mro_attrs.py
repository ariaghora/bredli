class Base:
    tag = "base"
    shared = 1

    def who(self):
        return "Base"

    def chain(self):
        return ["Base"]


class Mid(Base):
    tag = "mid"

    def who(self):
        return "Mid>" + super().who()

    def chain(self):
        return ["Mid"] + super().chain()


class Mixin:
    def hello(self):
        return "hello from Mixin"

    def chain(self):
        return ["Mixin"] + super().chain()


class Leaf(Mid):
    def chain(self):
        return ["Leaf"] + super().chain()


class Both(Mixin, Leaf):
    def chain(self):
        return ["Both"] + super().chain()


class A:
    def f(self):
        return "A"


class B(A):
    def f(self):
        return "B" + super().f()


class C(A):
    def f(self):
        return "C" + super().f()


class D(B, C):
    def f(self):
        return "D" + super().f()


l = Leaf()
b = Both()
print(l.who(), l.chain(), l.tag, l.shared)
print(b.who(), b.chain(), b.hello(), b.tag)
print(D().f())
print([k.__name__ for k in D.__mro__])
print([k.__name__ for k in Both.__mro__])
print(isinstance(b, Mixin), isinstance(l, Mixin), issubclass(Both, Mid))
print(Both.__bases__[0].__name__, len(Both.__bases__))
l.tag = "instance"
print(l.tag, Leaf.tag, Mid.tag, Base.tag)
Base.shared = 5
print(l.shared, b.shared)
Mid.shared = 9
print(l.shared, Base.shared)
print(getattr(b, "hello")(), hasattr(b, "nope"), getattr(b, "nope", "dflt"))
print(type(b).__name__, type(b) is Both, b.__class__ is Both)
x = Leaf()
y = x
z = Leaf()
print(x is y, x is z, x is not z)
fn = Leaf.who
print(fn(l))
