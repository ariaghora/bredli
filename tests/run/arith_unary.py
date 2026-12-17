# Unary minus and plus on ints, floats and bools
def neg(a: int) -> int:
    return -a


def pos(a: int) -> int:
    return +a


def fneg(a: float) -> float:
    return -a


print(neg(5), neg(-5), neg(0), pos(5), pos(-5), pos(0))
print(neg(neg(7)), -(-(-3)), +(+3), -+-+3)
print(fneg(1.5), fneg(-1.5), fneg(0.0), fneg(-0.0), +2.5, -(-2.5))
print(-True, +True, -False, +False)
print(neg(9223372036854775807), neg(-9223372036854775807))
x: int = 10
y: int = -x
print(x, y, -y, x + -y, x - -y)
print(not 0, not -1, - 3 * 2, -3 ** 2, (-3) ** 2)
