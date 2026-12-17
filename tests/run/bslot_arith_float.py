# arithmetic on float slots that hold a bool: results are ints, or floats with a float operand or /
f: float = True
g: float = False
h: float = True
print(f + f, f + g, g + g, f + 1, 1 + f, g + 1)
print(f - h, f - g, g - f, f - 1)
print(-f, -g, +f, +g)
print(f * h, f * g, f * 5, 5 * f)
print(f // h, g // f, f // 2, 7 // f)
print(f % h, g % f, f % 2, 7 % f)
print(f / h, g / f, f / 2, 7 / f)
print(f + 0.5, f * 2.5, f - 0.5, 2.5 - f, f / 0.5, f // 0.5, f % 0.4)
print(f ** 2, f ** 0, g ** 2, f ** 2.0, g ** 2.0)
r: float = 2.5 ** f
q: float = 2.5 ** g
print(r, q)
s: float = f + h
t: float = f + 0.5
print(s, t, f + h + h)
