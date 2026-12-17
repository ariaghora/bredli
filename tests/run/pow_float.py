# Float ** int and float ** float with results that stay finite and real
# (a variable base needs a constant exponent; a variable exponent needs a non-negative literal base)
def e2(b: float) -> float:
    r: float = 2.0 ** b
    return r


def e4(b: float) -> float:
    r: float = 4.0 ** b
    return r


def e10(b: float) -> float:
    r: float = 10.0 ** b
    return r


def fsq(a: float) -> float:
    return a ** 2


def fcube(a: float) -> float:
    return a ** 3


def fzero(a: float) -> float:
    return a ** 0


def finv(a: float) -> float:
    return a ** -2


def fone(a: float) -> float:
    r: float = a ** 1.0
    return r


print(fsq(1.5), fsq(-1.5), fsq(0.0), fsq(0.1))
print(2.0 ** 0.5, 10.0 ** 15, 2.0 ** 10, 2.0 ** 52, 2.0 ** -1, 2.0 ** -2)
print(e4(0.5), e4(1.5), e2(3.0), fcube(-2.0), fsq(-2.0))
print(fzero(0.0), fzero(-3.5), fone(8.0), fcube(0.5), finv(10.0))
print(e10(2.0), e10(-2.0), e2(0.0), fsq(2.5), fcube(-8.0))
print(1.5 ** 3, 0.5 ** 4, (-1.5) ** 3, 10.0 ** 20, 10.0 ** 22)
print(2 ** 0.5, 4 ** 0.5, 2.0 ** True)
x: float = 3.0
x **= 2
print(x)
x **= -1
print(x)
