# int() of an infinity raises OverflowError (exit 1), inf made by float arithmetic
def times10(x: float) -> float:
    return x * 10.0


def to_int(x: float) -> int:
    return int(x)


big: float = times10(1e308)
# (int(1e300) is a big int in CPython: canopy raises OverflowError there by decision, see tests/runtime)
print(big)
print(to_int(big))
print('not reached')
