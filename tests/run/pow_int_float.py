# int variable ** constant whole-number float exponent gives a float
def sq(n: int) -> float:
    r: float = n ** 2.0
    return r


def inv(n: int) -> float:
    r: float = n ** -1.0
    return r


def cube(n: int) -> float:
    r: float = n ** 3.0
    return r


def zero(n: int) -> float:
    r: float = n ** 0.0
    return r


print(sq(-3), sq(0), sq(7), sq(3037000499), sq(-3037000499))
print(inv(4), inv(-4), inv(3), inv(-1), inv(1), inv(9223372036854775807))
print(cube(-3), cube(2), cube(0), cube(1000000), cube(-1000000))
print(zero(0), zero(5), zero(-5))
k: int = 12
print(k ** 2.0, k ** -1.0, k ** 1.0, k ** 0.0)
