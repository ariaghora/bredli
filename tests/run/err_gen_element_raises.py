# the element raises partway: the items before it were produced and consumed, the items after it never are
def g(x: int) -> int:
    print("visit", x)
    return 10 // x


print(sum(g(x) for x in [5, 2, 0, 1]))
