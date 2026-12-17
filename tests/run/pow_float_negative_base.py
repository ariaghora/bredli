# negative float base: only constant whole exponents (a fractional exponent would give a complex number)
def sq(x: float) -> float:
    r: float = x ** 2.0
    return r


def cube(x: float) -> float:
    r: float = x ** 3.0
    return r


def inv_sq(x: float) -> float:
    r: float = x ** -2.0
    return r


neg: float = -1.5
print(neg ** 2, neg ** 2.0, neg ** 3, neg ** 3.0, neg ** -2, neg ** -2.0, neg ** -3, neg ** 0, neg ** 1.0)
print(sq(-2.5), sq(-0.1), sq(-1e10), sq(-0.0), cube(-2.5), cube(-0.1), cube(-0.0), inv_sq(-4.0), inv_sq(-0.5))
print((-2.0) ** 3, (-2.0) ** 3.0, (-2) ** 3.0, (-8) ** 2.0, (-2) ** 4.0, (-2) ** -2.0, (-1.5) ** 2, (-0.5) ** -3.0)
