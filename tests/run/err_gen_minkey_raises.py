# the key of min raises on the third item: the third item was produced, the fourth never
def g(x: int) -> int:
    print("visit", x)
    return x


def key(x: int) -> int:
    print("key", x)
    return 10 // (x - 3)


print(min((g(x) for x in [1, 2, 3, 4]), key=key))
