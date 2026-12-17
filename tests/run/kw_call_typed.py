# Keyword arguments in calls of a typed function with a default.
def add(a: int, b: int = 10) -> int:
    return a * 100 + b


def area(w: float, h: float = 2.0, scale: float = 1.0) -> float:
    return w * h * scale


def label(name: str, prefix: str = "<", suffix: str = ">") -> str:
    return prefix + name + suffix


print(add(1))
print(add(1, 2))
print(add(1, b=3))
print(add(b=4, a=5))
print(add(a=6))
print(area(3.0), area(3.0, scale=0.5), area(h=1.5, w=2.0), area(2, 3, 4))
print(label("x"), label("x", suffix="]"), label(suffix="!", name="n", prefix="#"))


def order(tag: str, v: int) -> int:
    print(tag)
    return v


print(add(b=order("b", 1), a=order("a", 2)))
print(add(order("first", 1), b=order("second", 2)))


class P:
    def __init__(self, x: int, y: int = 0) -> None:
        self.x = x
        self.y = y

    def m(self, a: int, b: int = 7) -> int:
        return self.x + self.y + a * 10 + b

    def bump(self, by: int = 1) -> None:
        self.x += by


p = P(x=1)
print(p.x, p.y)
q = P(y=5, x=2)
print(q.x, q.y)
print(q.m(1), q.m(b=1, a=2), q.m(a=3))
print(P(3, y=4).m(0))
q.bump()
q.bump(by=10)
print(q.x)
print(P(order("x", 1), y=order("y", 2)).m(b=order("b", 3), a=order("a", 4)))


def total(items: list[int], start: int = 0, step: int = 1) -> int:
    s = start
    for i in range(0, len(items), step):
        s += items[i]
    return s


print(total([1, 2, 3, 4]), total([1, 2, 3, 4], step=2), total(step=2, items=[1, 2, 3, 4], start=100))
