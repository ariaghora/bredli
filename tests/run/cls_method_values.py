# Methods used as values: bound methods stored and called later.
class A:
    def __init__(self, n: int) -> None:
        self.n = n

    def add(self, k: int) -> int:
        self.n += k
        return self.n


class B:
    def __init__(self) -> None:
        self.size = 3

    def add(self, k: int) -> int:
        return k * 2


objs = [A(1), A(5)]
fs = [o.add for o in objs]
print([f(2) for f in fs])
print(B().add(4), B().size)
print(A.add(objs[0], 10), objs[0].n)
