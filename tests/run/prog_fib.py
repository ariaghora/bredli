# fibonacci: iterative up to 90, recursive up to 25, ratios as floats
def fib_iter(n: int) -> int:
    a: int = 0
    b: int = 1
    for i in range(n):
        t: int = a + b
        a = b
        b = t
    return a


def fib_rec(n: int) -> int:
    if n < 2:
        return n
    return fib_rec(n - 1) + fib_rec(n - 2)


def ratio(n: int) -> float:
    return fib_iter(n + 1) / fib_iter(n)


for n in range(0, 16):
    print(n, fib_iter(n), fib_rec(n))
ok: bool = True
for n in range(26):
    if fib_iter(n) != fib_rec(n):
        ok = False
print('recursive matches iterative up to 25:', ok)
for n in range(10, 91, 10):
    print(n, fib_iter(n))
print(fib_iter(90))
print(fib_iter(91 - 1) + fib_iter(89))
for n in range(1, 3):
    print(ratio(n))
print(ratio(5), ratio(10), ratio(20), ratio(40), ratio(80))
phi: float = (1 + 5.0 ** 0.5) / 2
print(phi)
print(abs(ratio(80) - phi) < 1e-12)
print(fib_rec(25))
