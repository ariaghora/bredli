# Multiple inheritance: the method resolution order.
class A:
    def who(self) -> str:
        return "A"

    def chain(self) -> str:
        return "A"


class B(A):
    def who(self) -> str:
        return "B"

    def chain(self) -> str:
        return "B>" + super().chain()


class C(A):
    def who(self) -> str:
        return "C"

    def chain(self) -> str:
        return "C>" + super().chain()


class D(B, C):
    def chain(self) -> str:
        return "D>" + super().chain()


class Mixin:
    def hello(self) -> str:
        return "hello from " + self.name()

    def name(self) -> str:
        return "mixin"


class Both(D, Mixin):
    def name(self) -> str:
        return "both"


d = D()
print(d.who(), d.chain())
b = Both()
print(b.hello(), b.chain(), b.who())
print([k.__name__ for k in D.__mro__])
print([k.__name__ for k in Both.__mro__])
print(isinstance(b, Mixin), isinstance(d, Mixin), issubclass(Both, C))
print(D.__bases__[0].__name__, len(D.__bases__))
