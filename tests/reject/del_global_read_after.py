# expect-error: call to 'rd' reads the module variable 'g', which is not definitely assigned at this point
g = 1


def rd() -> int:
    return g


del g
print(rd())
