# any over a generator expression: the exception comes after the first items, no true item was found before it
def g(x: int) -> int:
    print("visit", x)
    return 10 // x


print(any(g(x) > 100 for x in [5, 4, 0, 1]))
