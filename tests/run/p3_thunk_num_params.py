# Numeric parameters of methods called through the dynamic path.
class Scaler:
    def __init__(self, k: float) -> None:
        self.k = k

    def scale(self, x: float) -> float:
        return self.k * x

    def bump(self, n: int) -> int:
        return n + 1

    def flag(self, b: bool) -> bool:
        return not b


def twice(x: float) -> float:
    return x * 2


def inc(n: int) -> int:
    return n + 1


# P3: an annotation is a hint. A call through a function value or a Value receiver passes the argument with its own tag:
# an int to a float parameter and a bool to an int parameter are accepted by a type checker and run in CPython.
fs = [twice]
gs = [inc]
print(fs[0](3), fs[0](True), fs[0](2.5))
print(gs[0](4), gs[0](True))
ss = [Scaler(1.5), Scaler(2)]
for s in ss:
    print(s.scale(2), s.scale(True), s.scale(0.5), s.bump(True), s.bump(7), s.flag(False))
m = getattr(ss[0], 'scale')
print(m(2))
name = 'bump'
print(getattr(ss[1], name)(True))
