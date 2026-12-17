# int() of a NaN raises ValueError (exit 1), nan made by inf - inf
def times10(x: float) -> float:
    return x * 10.0


def to_int(x: float) -> int:
    return int(x)


big: float = times10(1e308)
nan: float = big - big
print(nan)
print(to_int(5.5))
print(to_int(nan))
print('not reached')
