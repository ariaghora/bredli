# integer square root by Newton iteration, and float sqrt by Newton
def isqrt(n: int) -> int:
    if n < 2:
        return n
    x: int = n
    y: int = (x + n // x) // 2
    while y < x:
        x = y
        y = (x + n // x) // 2
    return x


def newton_sqrt(a: float) -> float:
    x: float = a if a > 1.0 else 1.0
    for i in range(60):
        x = (x + a / x) / 2.0
    return x


for n in range(0, 30, 3):
    print(n, isqrt(n))
print(isqrt(1000000), isqrt(999999), isqrt(1000001))
print(isqrt(2 ** 62), isqrt(4611686018427387903))
ok: bool = True
for n in range(0, 5000):
    r: int = isqrt(n)
    if r * r > n or (r + 1) * (r + 1) <= n:
        ok = False
print('isqrt exact for 0..4999:', ok)
print(newton_sqrt(2.0), newton_sqrt(9.0), newton_sqrt(0.25), newton_sqrt(1e10))
print(newton_sqrt(2.0) * newton_sqrt(2.0))
print(abs(newton_sqrt(10.0) - 3.1622776601683795) < 1e-12)
