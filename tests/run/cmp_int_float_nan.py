# Comparing ints with inf and nan
inf: float = float('inf')
nan: float = float('nan')


def cmp_all(a: int, b: float) -> None:
    print(a == b, a != b, a < b, a <= b, a > b, a >= b)


cmp_all(0, inf)
cmp_all(0, -inf)
cmp_all(0, nan)
cmp_all(9223372036854775807, inf)
cmp_all(-9223372036854775807 - 1, -inf)
cmp_all(9223372036854775807, nan)
print(inf > 9223372036854775807, -inf < -9223372036854775807)
print(nan == 0, nan != 0, nan < 0, nan > 0)
