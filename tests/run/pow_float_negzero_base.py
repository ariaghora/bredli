# constant base -0.0 ** variable exponent: sign of zero and exponent cases follow CPython
def pf(e: float) -> float:
    r: float = (-0.0) ** e
    return r


def pi(e: int) -> float:
    r: float = (-0.0) ** e
    return r


print(pf(2.0), pf(3.0), pf(0.5), pf(0.0), pf(1.0), pf(4.0), pf(-0.0), pf(7.0), pf(1.5))
print(pi(0), pi(1), pi(2), pi(3), pi(10), pi(11))
print(str(pf(3.0)), str(pf(2.0)))
print(pf(3.0) == 0.0, pf(3.0) < 0.0, pf(3.0) > 0.0)
