# Real annotation mismatches involving math.* constants/functions and mixed values still warn and match python3,
# while valid math.* uses produce no spurious warnings.
# warning: 16: take_int is declared to return int (line 15), but float is returned here [-Wannotation]
# warning: 42: bad_var is declared int at line 42, but float is assigned here [-Wannotation]
# warning: 44: parameter 'n' of pass_int is int (line 19), but float is passed here [-Wannotation]
# warning: 45: parameter 's' of pass_str is str (line 23), but int is passed here [-Wannotation]
# warning: 46: parameter 'n' of pass_int is int (line 19), but float is passed here [-Wannotation]
# warning: 47: parameter 'n' of pass_int is int (line 19), but float is passed here [-Wannotation]
# warning: 50: Box.n is declared int at line 28, but float is assigned here [-Wannotation]
import math
import math as m
from math import cos as mcos, floor as mfloor, pi as mpi


def take_int() -> int:
    return math.cos(0.0)


def pass_int(n: int) -> int:
    return n


def pass_str(s: str) -> str:
    return s


class Box:
    n: int

    def __init__(self, n: int) -> None:
        self.n = n


def id_untyped(x):
    return x


def ret_from_untyped(x) -> int:
    return id_untyped(x)


bad_var: int = math.pi
print(bad_var, type(bad_var).__name__)
print(pass_int(math.sqrt(9.0)), pass_int(mfloor(2.9)))
print(pass_str(mfloor(3.7)), pass_str("ok"))
print(pass_int(mcos(0.0)))
print(pass_int(m.sin(0.0) + mpi))
print(take_int())
b = Box(1)
b.n = math.pi
print(b.n)
print(ret_from_untyped(42), ret_from_untyped("hi"))
