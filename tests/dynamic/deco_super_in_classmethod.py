# super() whose receiver is a class: inside a @classmethod (zero-argument form) and super(C, cls) in classmethods and staticmethods.
class A:
    tag = 'A'

    def __init__(self, v):
        self.v = v

    @classmethod
    def make(cls, a):
        return cls(a + 1)

    @classmethod
    def who(cls):
        return cls.tag

    @classmethod
    def build(cls, *a, **k):
        return (cls.__name__, a, sorted(k.items()))

    @staticmethod
    def s(a):
        return a


class B(A):
    tag = 'B'

    @classmethod
    def make(cls, a):
        return super().make(a * 10)

    @classmethod
    def who(cls):
        return super().who() + '!' + cls.tag

    @classmethod
    def build(cls, *a, **k):
        return super().build(1, *a, z=2, **k)

    @staticmethod
    def s(a):
        return super(B, B).s(a) + 1


class C(B):
    @classmethod
    def who(cls):
        return 'C>' + super().who()

    @classmethod
    def c2(cls):
        return 'C2' + super(C, cls).who()


print(B.make(2).v, type(B.make(2)).__name__, B(0).make(3).v)
print(A.who(), B.who(), C.who(), C(0).who(), C.c2())
print(B.build(5, q=1), C.build())
print(B.s(1))
