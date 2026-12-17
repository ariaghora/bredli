# constant base -0.0 ** negative variable exponent raises ZeroDivisionError (exit 1)
def pf(e: float) -> float:
    r: float = (-0.0) ** e
    return r


print(pf(2.0), pf(3.0), pf(0.0))
print('before')
print(pf(-3.0))
print('not reached')
