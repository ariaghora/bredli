# float ** huge whole exponents that do not overflow: underflow to 0.0, +-1.0 and 0.0 bases
def huge(x: float) -> float:
    r: float = x ** 1e300
    return r


def huge_neg(x: float) -> float:
    r: float = x ** -1e300
    return r


print(huge(0.5), huge(-0.5), huge(1.0), huge(-1.0))
print(huge(0.0), huge(-0.0))
print(huge_neg(1.0), huge_neg(-1.0), huge_neg(2.0), huge_neg(-2.0))
print(0.5 ** 1e300)
print(1.0 ** 1e300, 1.0 ** -1e300)
x: float = -1.0
y: float = x ** 1e300
print(y)
z: float = x ** 1e300 + 1.0
print(z)
print(huge(0.999), huge(0.25))
