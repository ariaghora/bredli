# A mutable default value shared between calls.
def collect(x: int, acc: list[int] = []) -> list[int]:
    acc.append(x)
    return acc


print(collect(1))
print(collect(2))
print(collect(3, []))
print(collect(4))

calls = [0]


def compute() -> int:
    calls[0] += 1
    return calls[0] * 10


def use(n: int = compute()) -> int:
    return n + 1


print(calls)
print(use(), use(), use(5), calls)

LIMIT = 10


def clip(x: int, hi: int = LIMIT) -> int:
    return x if x < hi else hi


LIMIT = 99
print(clip(3), clip(50), clip(50, 60))


def expr(k: int = 1 + 2, s: str = "a" * 3) -> str:
    return s * k


print(expr(), expr(2), expr(s="z"))


class Acc:
    def __init__(self, items: list[int] = []) -> None:
        self.items = items

    def add(self, v: int, extra: list[int] = [7]) -> int:
        self.items.append(v)
        extra.append(v)
        return len(extra)


a = Acc()
b = Acc()
a.add(1)
print(b.items, a.items)
print(a.add(2), b.add(3))


def show(tag: str) -> int:
    print("eval", tag)
    return 1


print("start")


def f(x: int = show("x"), y: int = show("y")) -> int:
    return x + y


print("defined")
print(f(), f(), f(5))


def scale(x: float = 3) -> float:
    return x / 2


N = 7


def scale2(x: float = N) -> float:
    return x / 2


N = 8
print(scale(), scale(1), scale2(), scale2(N))


def kwonly(*, lst: list[int] = [], n: int = 2 * 3) -> int:
    lst.append(n)
    return len(lst)


print(kwonly(), kwonly(), kwonly(n=1), kwonly(lst=[]))
