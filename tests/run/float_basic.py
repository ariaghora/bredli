# Basic float arithmetic, comparisons and augmented assignment
def area(r: float) -> float:
    return 3.14159 * r * r


print(1.5 + 2.25, 1.5 - 2.25, 1.5 * 2.25, 1.5 / 2.25)
print(0.1 + 0.2, 0.1 + 0.2 == 0.3, 0.1 * 3, 1.1 * 1.1)
print(area(1.0), area(2.5), area(0.0))
print(-1.5 * -2.0, -1.5 + 1.5, 0.0 * -1.0, 5.0 - 5.0)
print(1e3, 1e0, 1.5e2, 12.5e-1, 0.5e1, 1_000.5, 1_0.2_5)
print(.5, 5., 0.0, 00.5)
x: float = 1.0
x += 0.5
x *= 3.0
x -= 0.25
x /= 2.0
print(x)
y: float = 10.0
y /= 4
print(y, y * 4, y // 1, y % 1)
print(abs(-2.5), abs(2.5), abs(-0.0), min(1.5, -2.5), max(1.5, -2.5), min(0.1, 0.2), max(3.0, 3.0))
print(1.0 == 1.0, 1.5 != 1.5, 2.5 < 3.5, 2.5 >= 3.5)
