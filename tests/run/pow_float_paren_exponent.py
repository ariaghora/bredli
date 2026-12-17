# float ** a parenthesized literal exponent counts as the literal: (-1), (2.0), (-2.0), (2)
def inv(x: float) -> float:
    r: float = x ** (-1)
    return r


def sq_f(x: float) -> float:
    r: float = x ** (2.0)
    return r


def inv_f(x: float) -> float:
    r: float = x ** (-2.0)
    return r


def sq_i(x: float) -> float:
    r: float = x ** (2)
    return r


print(inv(2.0), inv(-4.0), inv(0.5), inv(1.0), inv(-1.0))
print(sq_f(1.5), sq_f(-1.5), sq_f(0.0), sq_f(-3.0))
print(inv_f(2.0), inv_f(-2.0), inv_f(0.5))
print(sq_i(1.5), sq_i(-1.5), sq_i(3.0), sq_i(-0.0))
n: int = 3
m: int = -3
print(n ** (2.0), m ** (2.0), n ** (-1.0), m ** (-2.0))
x: float = -2.5
y: float = x ** (2.0)
z: float = x ** (-1)
print(y, z, x ** (3))
