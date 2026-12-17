# 0.0 ** negative constant raises ZeroDivisionError in CPython (C pow would give inf)
def pm2(base: float) -> float:
    return base ** -2


def p2(base: float) -> float:
    return base ** 2


def p0(base: float) -> float:
    return base ** 0


def pm1(base: float) -> float:
    return base ** -1


print(pm2(2.0))
print(p2(0.0))
print(p0(0.0))
print(pm1(0.0))
print("unreachable")
