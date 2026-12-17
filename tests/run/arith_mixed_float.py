# Mixed int and float arithmetic promotes to float
def f(a: int, b: float) -> float:
    return a + b


def g(a: float, b: int) -> float:
    return a * b


print(f(1, 2.5), f(-1, 2.5), f(0, 0.0), f(3, -3.0))
print(g(2.5, 2), g(-2.5, 2), g(2.5, -2), g(0.5, 0))
print(1 + 2.0, 3 - 0.5, 2 * 0.25, 7 / 2.0)
print(1 + 2.0 == 3, 3.0 * 3 == 9, 0.1 + 0.2 == 0.3)
acc: float = 0.0
for i in range(1, 11):
    acc += i
    acc *= 1.5
print(acc)
n: int = 3
print(n + 0.5, n - 0.5, n * 0.5, n / 0.5, n // 0.5, n % 0.5)
print(True + 0.5, 0.5 + True, True * 2.5)
