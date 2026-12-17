# constant non-negative int base ** float-slot exponent: int for True / non-negative int exponents, float otherwise
def pw3(f: float) -> float:
    r: float = 3 ** f
    return r


def pw0(f: float) -> float:
    r: float = 0 ** f
    return r


def pw1(f: float) -> float:
    r: float = 1 ** f
    return r


def pw2(f: float) -> float:
    r: float = 2 ** f
    return r


print(pw3(True), pw3(False), pw3(0), pw3(1), pw3(2), pw3(38))
print(pw3(-1), pw3(-2), pw3(-5))
print(pw3(2.0), pw3(0.0), pw3(-1.0), pw3(0.5), pw3(-0.5), pw3(3.0))
print(pw0(True), pw0(False), pw0(0), pw0(5), pw0(0.5), pw0(2.0), pw0(0.0))
print(pw1(True), pw1(0), pw1(7), pw1(-1), pw1(-3), pw1(0.5), pw1(-2.0))
print(pw2(62), pw2(10), pw2(0), pw2(-1), pw2(-10), pw2(10.0), pw2(-1074.0))
f: float = True
r: float = 3 ** f
print(r)
f = 4
r = 3 ** f
print(r)
f = -4
r = 3 ** f
print(r)
f = 4.0
r = 3 ** f
print(r)
f = False
r = 3 ** f
print(r)
