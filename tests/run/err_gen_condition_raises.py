# a condition raises partway through a max over a generator expression
def ok(x: int) -> bool:
    print("cond", x)
    if x == 3:
        raise ValueError("three")
    return x > 0


def g(x: int) -> int:
    print("visit", x)
    return x


print(max(g(x) for x in [1, 2, 3, 4] if ok(x)))
