# numeric integration: trapezoid and Simpson on x*x*x and 1/(1+x*x)
def f(which: int, x: float) -> float:
    if which == 0:
        return x * x * x
    return 1.0 / (1.0 + x * x)


def trapezoid(which: int, a: float, b: float, n: int) -> float:
    h: float = (b - a) / n
    s: float = 0.5 * (f(which, a) + f(which, b))
    for i in range(1, n):
        s += f(which, a + i * h)
    return s * h


def simpson(which: int, a: float, b: float, n: int) -> float:
    h: float = (b - a) / n
    s: float = f(which, a) + f(which, b)
    for i in range(1, n):
        if i % 2 == 1:
            s += 4.0 * f(which, a + i * h)
        else:
            s += 2.0 * f(which, a + i * h)
    return s * h / 3.0


def midpoint(which: int, a: float, b: float, n: int) -> float:
    h: float = (b - a) / n
    s: float = 0.0
    for i in range(n):
        s += f(which, a + (i + 0.5) * h)
    return s * h


N: int = 10000
print('cube trapezoid', trapezoid(0, 0.0, 1.0, N))
print('cube simpson  ', simpson(0, 0.0, 1.0, N))
print('cube midpoint ', midpoint(0, 0.0, 1.0, N))
print('lorentz trapezoid', trapezoid(1, 0.0, 1.0, N))
print('lorentz simpson  ', simpson(1, 0.0, 1.0, N))
print('lorentz midpoint ', midpoint(1, 0.0, 1.0, N))
print('4 * lorentz', 4.0 * simpson(1, 0.0, 1.0, N))
print('cube on [-1, 2]', simpson(0, -1.0, 2.0, 100))
print(abs(simpson(0, 0.0, 1.0, N) - 0.25) < 1e-12)
print(trapezoid(0, 0.0, 1.0, 1), trapezoid(0, 0.0, 1.0, 2))
