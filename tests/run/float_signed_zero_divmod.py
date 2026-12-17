# Signed zero results of float // and % (zero numerator with negative operands)
def fd(a: float, b: float) -> float:
    return a // b


def fm(a: float, b: float) -> float:
    return a % b


print(fd(0.0, 5.0), fd(0.0, -5.0), fd(-0.0, 5.0), fd(-0.0, -5.0))
print(fm(0.0, 5.0), fm(0.0, -5.0), fm(-0.0, 5.0), fm(-0.0, -5.0))
print(fm(6.0, -3.0), fm(-6.0, 3.0), fm(-6.0, -3.0), fm(6.0, 3.0))
print(fd(-1.0, 1e300), fd(1.0, -1e300))
print(1.0 / -1e300 * 1e-300, -0.0 == 0.0, -0.0 + 0.0, -0.0 - 0.0)
