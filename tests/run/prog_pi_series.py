# pi from the Leibniz and Nilakantha partial sums
def leibniz(terms: int) -> float:
    s: float = 0.0
    sign: float = 1.0
    for k in range(terms):
        s += sign / (2 * k + 1)
        sign = -sign
    return 4.0 * s


def nilakantha(terms: int) -> float:
    pi: float = 3.0
    sign: float = 1.0
    n: int = 2
    for i in range(terms):
        pi += sign * 4.0 / (n * (n + 1) * (n + 2))
        sign = -sign
        n += 2
    return pi


for t in range(1, 6):
    print(t, leibniz(t), nilakantha(t))
print(leibniz(10))
print(leibniz(1000))
print(leibniz(100000))
print(nilakantha(10))
print(nilakantha(100))
print(nilakantha(10000))
print(abs(leibniz(100000) - 3.141592653589793) < 1e-4)
print(abs(nilakantha(100) - 3.141592653589793) < 1e-6)
best: float = 0.0
for t in range(1, 2000, 199):
    best = nilakantha(t)
    print(t, abs(best - 3.141592653589793) < 1e-3)
