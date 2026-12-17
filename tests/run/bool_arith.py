# bool is an int: arithmetic, printing and conversion
x: int = True + True
print(x, True + 1, 1 + True, True * 5, False * 5, True - 1, False - True)
print(True, False, -True, -False, +True, abs(True), abs(False))
print(True + True + True, True * True, True // True, False // True, True % True)
print(True / True, False / True, True + 0.5, True * 1.5)
print(True ** 5, True ** 0, False ** 0, False ** 3)


def f(b: bool) -> int:
    return b + 10


def g(b: bool, n: int) -> int:
    return b * n


print(f(True), f(False), g(True, 7), g(False, 7))
count: int = 0
for i in range(10):
    count += i % 2 == 0
print(count)
t: int = True
t += 1
print(t)
print(max(True, False), min(True, False), max(True, 0), min(False, 1))
print(int(True) + int(False), float(True) + 1, str(True) + str(False))
