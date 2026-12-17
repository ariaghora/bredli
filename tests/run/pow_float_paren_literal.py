# float ** literal exponent in any brackets or minus form: -(2.0), ((2.0)), ((-1)), (-(2.0)), -((2.0))
def minus_outside(x: float) -> float:
    r: float = x ** -(2.0)
    return r


def double_paren(x: float) -> float:
    r: float = x ** ((2.0))
    return r


def double_paren_neg_int(x: float) -> float:
    r: float = x ** ((-1))
    return r


def minus_inside(x: float) -> float:
    r: float = x ** (-(2.0))
    return r


def minus_double_paren(x: float) -> float:
    r: float = x ** -((2.0))
    return r


def triple_paren_int(x: float) -> float:
    r: float = x ** (((3)))
    return r


print(minus_outside(2.0), minus_outside(-2.0), minus_outside(0.5), minus_outside(-0.5), minus_outside(4.0))
print(double_paren(2.0), double_paren(-2.0), double_paren(1.5), double_paren(-1.5), double_paren(0.0), double_paren(-0.0))
print(double_paren_neg_int(2.0), double_paren_neg_int(-2.0), double_paren_neg_int(0.5), double_paren_neg_int(-4.0))
print(minus_inside(2.0), minus_inside(-2.0), minus_inside(0.25), minus_inside(-0.25), minus_inside(10.0))
print(minus_double_paren(3.0), minus_double_paren(-3.0), minus_double_paren(0.1), minus_double_paren(-0.1))
print(triple_paren_int(2.0), triple_paren_int(-2.0), triple_paren_int(1.5), triple_paren_int(-1.5))
neg: float = -2.5
print(neg ** -(2.0), neg ** ((2.0)), neg ** ((-1)), neg ** (-(2.0)))
pos: float = 1.25
print(pos ** -(2.0), pos ** ((2.0)), pos ** ((-1)), pos ** (-(2.0)))
print(neg ** -(2), neg ** ((2)), neg ** (-((1))))
