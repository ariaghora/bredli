# float ** constant int that overflows raises OverflowError in CPython (C pow would give inf)
def p10(base: float) -> float:
    return base ** 10


def p1023(base: float) -> float:
    return base ** 1023


def p1074(base: float) -> float:
    return base ** 1074


def p1024(base: float) -> float:
    return base ** 1024


print(p10(2.0))
print(p1023(2.0))
print(p1074(0.5))
print(p1024(2.0))
print("unreachable")
