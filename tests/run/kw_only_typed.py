# Keyword-only parameters of a typed function.
def f(a: int, *, b: int, c: int = 3) -> int:
    return a * 100 + b * 10 + c


print(f(1, b=2))
print(f(1, b=2, c=4))
print(f(b=5, a=6, c=7))
print(f(c=1, b=2, a=3))


def only(*, p: int, q: str = "x") -> str:
    return q * p


print(only(p=3), only(q="ab", p=2))


class K:
    def __init__(self, x: int, *, scale: int = 2) -> None:
        self.x = x * scale

    def area(self, w: int = 1, *, k: int) -> int:
        return self.x * w * k


k = K(5, scale=3)
print(k.x, K(5).x)
print(k.area(k=2), k.area(3, k=2), k.area(k=1, w=4))
