# The @ operator through __matmul__.
class M:
    def __init__(self, v: int) -> None:
        self.v = v

    def __matmul__(self, other: M) -> M:
        return M(self.v * 10 + other.v)

    def __imatmul__(self, other: M) -> M:
        self.v = self.v * 100 + other.v
        return self

    def __rmatmul__(self, other: int) -> M:
        return M(other * 1000 + self.v)


class N:
    def __init__(self, v: int) -> None:
        self.v = v

    def __matmul__(self, other: N) -> N:
        return N(self.v + other.v)


a = M(1)
b = M(2)
c = a @ b
print(c.v)
d = 7 @ a
print(d.v)
al = a
a @= b
print(a.v, al.v, a == al)
n = N(3)
m2 = n
n @= N(4)
print(n.v, m2.v)
print((a @ b @ b).v)
