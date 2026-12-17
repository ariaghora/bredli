# Midpoint and trapezoid integration of x*x on [0,1] and Newton sqrt iteration
def midpoint(n: int) -> float:
    h: float = 1.0 / n
    s: float = 0.0
    for i in range(n):
        x: float = (i + 0.5) * h
        s += x * x
    return s * h


def trapezoid(n: int) -> float:
    h: float = 1.0 / n
    s: float = 0.0
    for i in range(1, n):
        x: float = i * h
        s += x * x
    return h * (s + 0.5 * (0.0 + 1.0))


def newton_sqrt(a: float, iters: int) -> float:
    x: float = a
    for k in range(iters):
        x = 0.5 * (x + a / x)
    return x


print(midpoint(1000))
print(trapezoid(1000))
print(midpoint(10), trapezoid(10))
print(newton_sqrt(2.0, 6), newton_sqrt(2.0, 30))
print(newton_sqrt(9.0, 20), newton_sqrt(0.25, 20), newton_sqrt(1e6, 40))
print(newton_sqrt(2.0, 30) * newton_sqrt(2.0, 30))
