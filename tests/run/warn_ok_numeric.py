# int and bool into float slots, bool into int, in annotations, arguments and returns.
def takes(f: float, i: int) -> float:
    return f + i


def flag() -> int:
    return True


f: float = 1
g: float = True
i: int = True
print(takes(2, 3), f, g, i, flag())
