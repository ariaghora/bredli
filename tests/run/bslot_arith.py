# arithmetic on int slots that hold a bool: results are ints, or floats with a float operand or /
a: int = True
b: int = False
print(a + a, a + b, b + b, a + 1, 1 + a, b + 1)
print(a - a, a - b, b - a, a - 1, 1 - a)
print(-a, -b, +a, +b, - -a)
print(a * a, a * b, a * 5, 5 * a, b * 5, a * -3)
print(a // a, b // a, a // 2, 7 // a, -7 // a, a // -2)
print(a % a, b % a, a % 2, 7 % a, -7 % a, a % -2)
print(a ** 0, a ** 1, a ** 2, b ** 0, b ** 1, b ** 3, a ** 62)
print(a << 0, a << 3, a << a, b << 5, 3 << a, -a << 62)
print(a / a, b / a, a / 2, 7 / a, a / -4)
print(a + 0.5, 0.5 + a, a - 0.5, 0.5 - a, a * 2.5, 2.5 * a, b * 2.5)
print(a // 0.5, b // 0.5, a % 0.4, -a % 0.4, a % 0.5)
print(a ** 2.0, a ** 0.0)
s: int = a + a
t: int = a + b
u: float = a + 0.5
v: float = a + a
w: int = a * b
x: int = a - a
print(s, t, u, v, w, x)
print(a + a + a + a, a * 3 - a, (a + b) * (a + a))
