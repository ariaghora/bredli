class A:
    def __init__(self, a, b=2, c=3):
        self.a = a
        self.b = b
        self.c = c

    def total(self, scale=1, offset=0):
        return (self.a + self.b + self.c) * scale + offset


class B(A):
    def __init__(self, a, extra=10, b=2, c=3):
        super().__init__(a, b=b, c=c)
        self.extra = extra

    def total(self, scale=1, offset=0):
        return super().total(offset=offset, scale=scale) + self.extra


class E(B):
    pass


x = A(1)
y = A(1, c=5)
z = A(b=7, a=1)
print(x.total(), y.total(), z.total(scale=2), z.total(offset=1, scale=3))
w = B(1, 20, b=1, c=1)
print(w.total(), w.extra, w.b, w.c)
print(E(2).total(2), E(a=3, extra=0).total())
try:
    A()
except TypeError as e:
    print("TypeError", e)
try:
    A(1, 2, 3, 4)
except TypeError as e:
    print("TypeError", e)
try:
    x.total(bogus=1)
except TypeError as e:
    print("TypeError", e)
try:
    A(1, a=1)
except TypeError as e:
    print("TypeError", e)
