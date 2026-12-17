# All six comparison operators on ints and floats
def show(a: int, b: int) -> None:
    print(a, b, a == b, a != b, a < b, a <= b, a > b, a >= b)


def showf(a: float, b: float) -> None:
    print(a, b, a == b, a != b, a < b, a <= b, a > b, a >= b)


show(1, 2)
show(2, 1)
show(3, 3)
show(-1, 1)
show(-2, -3)
show(0, 0)
show(-9223372036854775807 - 1, 9223372036854775807)
show(9223372036854775807, 9223372036854775806)
showf(0.1 + 0.2, 0.3)
showf(1.5, 1.5)
showf(-0.0, 0.0)
showf(1e300, 1e-300)
showf(-1.5, -2.5)
r: bool = 3 < 4
print(r, (3 < 4) == (5 < 6), (1 < 2) < (3 < 4), 1 < 2 == 2 > 1)
