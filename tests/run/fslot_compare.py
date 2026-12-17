# comparisons on floats holding ints or floats, including the 2**53 + 1 precision trap
f: float = 1
print(f == 1, f == 1.0, f != 1, f < 1.5, f > 0, f <= 1, f >= 2)
print(0 < f < 2, 1 < f < 2, 0.5 < f <= 1, f == f)
a: float = 9007199254740993
b: float = 9007199254740992.0
print(a == b, a != b, a > b, a >= b, a < b, a <= b)
print(b == a, b < a, b > a)
print(a == 9007199254740992, a == 9007199254740993, b == 9007199254740992)
print(min(a, b), max(a, b), min(b, a), max(b, a))
c: float = 9223372036854775807
d: float = 9223372036854775807.0
print(c == d, c < d, c > d, c != d)
e: float = -9223372036854775807 - 1
h: float = -9223372036854775808.0
print(e == h, e < h, e > h)
print(f == True, f > False)
n: float = 0
m: float = -0.0
print(n == m, n < m, n > m)
