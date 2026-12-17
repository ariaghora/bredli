# A default value that does not fit its parameter's annotation: the annotation is only a hint (it warns with -Wannotation,
# canopy docs/GAPS.md), so the call that uses the default runs exactly like python3 and raises no TypeError of its own.
def f(a: int = [1], b: str = ..., c: float = {1: 2}):
    return (a, b, c)


print(f())
print(f(5))
print(f(c=1.5, a=7))


class C:
    def __init__(self, x: int = [3]):
        self.x = x

    def m(self, a: int = ..., *, k: str = [9]):
        return (a, k)


print(C().x, C(4).x, C().m(), C().m(1, k='z'))
h = f
print(h(), h(1))


def n(a: int = (1, 2)):
    return a


print(n(), n(3), [n() for _ in range(2)])


def o(a: int = [1]):
    return a


print(o() is o(), o())


def p(a: list[int] = 5, b: dict[str, int] = 'x', c: bool = [0]):
    return (a, b, c)


print(p())
print(p([1]))


def q(a: str = [1]):
    return a


print(q())
