def make(base: int) -> int:
    class Local:
        step = 3

        def __init__(self, v: int) -> None:
            self.v = v

        def total(self) -> int:
            return self.v + base + Local.step

    return Local(4).total()


print(make(10))
print(make(20))


def factory(n: int):
    class K:
        size = n

    return K


A = factory(1)
B = factory(2)
print(A is B, A.size, B.size, A.__name__, A.__qualname__)
print(type(A()) is A)
