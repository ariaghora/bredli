# int() on floats (truncation toward zero), bools and ints
print(int(3.9), int(-3.9), int(3.1), int(-3.1), int(0.9), int(-0.9))
print(int(-0.5), int(0.5), int(0.0), int(-0.0), int(2.0), int(-2.0))
print(int(True), int(False), int(7), int(-7), int(0))
print(int(1e15), int(-1e15), int(123456789.987), int(2.5e9))
print(int(4611686018427387904.0), int(-4611686018427387904.0))
print(int(9007199254740992.0), int(1e18), int(9.2e18))
print(int(0.1 + 0.2), int(0.1 * 10), int(2.675 * 100), int(1 / 3), int(-1 / 3))


def trunc(x: float) -> int:
    return int(x)


print(trunc(5.999999), trunc(-5.999999), trunc(1e10), trunc(-1e10), trunc(0.0))
print(int(3.9) + 1, int(-3.9) - 1, int(7 / 2), int(-7 / 2), int(7 // 2.0))
print(int(5) + int(True) + int(2.9))
