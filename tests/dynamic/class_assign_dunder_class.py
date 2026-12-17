class A:
    def __init__(self) -> None:
        self.x = 1


class B:
    def __init__(self) -> None:
        self.x = 2


o = A()
n = '__cl' + 'ass__'
c = getattr(o, n)
print(c, c == getattr(A(), n), c == getattr(B(), n))
print(getattr(B(), n)().x)
setattr(o, n, getattr(B(), n))
print(o.x)
