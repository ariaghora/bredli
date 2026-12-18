# Annotated functions, methods, variables and returns fed from math.* stay clean (zero warnings)
# and preserve CPython int/bool/float numeric slot semantics.
import math
import math as m
from math import floor, pi, sin


def dot2(ax: float, ay: float, bx: float, by: float) -> float:
    return math.sqrt(ax * bx + ay * by)


def step(angle: float) -> float:
    ca: float = math.cos(angle)
    sa: float = sin(angle)
    ca += m.sin(angle * 0.5)
    return dot2(ca, sa, ca, sa)


def int_from_floor(x: float) -> int:
    return floor(x)


def flag_is_finite(x: float) -> bool:
    return math.isfinite(x)


def keep_float_slot(x: float) -> float:
    return x


def keep_int_slot(x: int) -> int:
    return x


class Vec:
    x: float
    y: float

    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y

    def length(self, scale: float) -> float:
        return math.sqrt(self.x * self.x + self.y * self.y) * scale


def main() -> None:
    ang = 0.25 * pi
    print(round(step(ang), 6))
    print(int_from_floor(math.e * 2.0))
    print(flag_is_finite(math.cos(0.0)))
    v = Vec(math.cos(ang), math.sin(ang))
    print(round(v.length(m.sqrt(4.0)), 6))
    a = keep_float_slot(3)
    b = keep_float_slot(True)
    c = keep_float_slot(math.cos(0.0))
    d = keep_int_slot(True)
    e = keep_int_slot(floor(3.9))
    print(a, type(a).__name__, b, type(b).__name__, c, type(c).__name__)
    print(d, type(d).__name__, e, type(e).__name__)


main()
