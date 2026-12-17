# non-negative constant base ** variable exponent: float and int bases, float and int exponents
def two_to(e: float) -> float:
    r: float = 2.0 ** e
    return r


def ten_to(e: float) -> float:
    r: float = 10 ** e
    return r


def zero_to(e: float) -> float:
    r: float = 0 ** e
    return r


def one_to(e: float) -> float:
    r: float = 1.0 ** e
    return r


def base_f(e: int) -> float:
    return 2.5 ** e


print(two_to(0.5), two_to(2.0), two_to(-1.0), two_to(10.0), two_to(-0.5), two_to(0.0))
print(two_to(62.0), two_to(100.0), two_to(-1074.0), two_to(-1000.0), two_to(1023.0))
print(ten_to(0.5), ten_to(2.0), ten_to(-2.0), ten_to(15.0), ten_to(-5.0), ten_to(0.0))
print(zero_to(0.5), zero_to(2.0), zero_to(0.0), one_to(0.5), one_to(-3.0), one_to(100.0))
print(base_f(2), base_f(-2), base_f(0), base_f(3), base_f(10))
print(4.0 ** 0.5, 2.0 ** 0.5, 9.0 ** 0.5, 0.0 ** 0.5, 1.0 ** 0.25, 4 ** 0.5, 2 ** 0.5)
third: float = 1.0 / 3.0
print(8.0 ** third, 27 ** third, 0.25 ** 0.5, 1e10 ** 0.5)
