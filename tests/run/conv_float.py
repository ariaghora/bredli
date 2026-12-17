# float() on ints, bools and floats
print(float(3), float(-3), float(0), float(True), float(False), float(2.5))
print(float(1), float(10), float(100), float(1000000), float(-1000000))
print(float(9007199254740992), float(9007199254740993), float(9007199254740995))
print(float(9223372036854775807), float(-9223372036854775807 - 1))
print(float(123456789012345678), float(1000000000000000), float(10000000000000000))


def to_f(n: int) -> float:
    return float(n)


print(to_f(5) / 2, to_f(-5) / 2, to_f(0), to_f(7) // 2, to_f(7) % 2)
print(float(float(1.5)), float(int(2.9)), float(True) + float(True))
print(float(5) == 5, float(5) == 5.0, float(2 ** 53) == 2 ** 53)
x: float = float(10)
print(x, x / 4, float(3) * float(4))
