# float variable ** constant whole-number exponent: 2, 2.0, -1, -1.0, 0, 1, 3
def sq(x: float) -> float:
    return x ** 2


def sq_f(x: float) -> float:
    r: float = x ** 2.0
    return r


def inv(x: float) -> float:
    return x ** -1


def inv_f(x: float) -> float:
    r: float = x ** -1.0
    return r


def cube(x: float) -> float:
    return x ** 3


def cube_f(x: float) -> float:
    r: float = x ** 3.0
    return r


def zero(x: float) -> float:
    r: float = x ** 0.0
    return r


print(sq(1.5), sq(-1.5), sq(0.1), sq(1.1), sq(0.0), sq(-0.0), sq(1e100))
print(sq_f(1.5), sq_f(-1.5), sq_f(0.1), sq_f(1.1), sq_f(0.0), sq_f(-0.0), sq_f(1e100))
print(inv(4.0), inv(-8.0), inv(0.1), inv(3.0), inv(-0.25), inv(1.0))
print(inv_f(4.0), inv_f(-8.0), inv_f(0.1), inv_f(3.0), inv_f(-0.25), inv_f(1.0))
print(cube(2.0), cube(-2.0), cube(1.1), cube(-0.0), cube(0.5))
print(cube_f(2.0), cube_f(-2.0), cube_f(1.1), cube_f(-0.0), cube_f(0.5))
print(zero(0.0), zero(2.5), zero(-3.0), zero(1e300))
x: float = 2.5
print(x ** 2, x ** 2.0, x ** 3, x ** 3.0, x ** -1, x ** -1.0, x ** 0, x ** 0.0, x ** 1, x ** 1.0)
y: float = x ** 2 + x ** 2.0 - x ** -1
print(y)
