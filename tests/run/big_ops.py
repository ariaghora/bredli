# Big-integer operators: arithmetic, shifts and bit operations past int64.
import math

A: int = 10 ** 30
B: int = -(7 ** 40)
C: int = 2 ** 64 + 12345
SMALL: int = 12

print(A, B, C)
print(A + B, A - B, A * B, A * C)
print(A // 7, A % 7, B // 7, B % 7, A // B, A % B, B // A, B % A)
print(A ** 2, B ** 3, 3 ** 100, (-3) ** 101)
print(-A, abs(B), +A, ~A, ~B)
print(A << 5, A >> 5, B << 70, B >> 70, A >> 200, B >> 200, 1 << 100)
print(A & C, A | C, A ^ C, B & C, B | C, B ^ C, B & SMALL, B | SMALL, B ^ SMALL)
print(A < B, A > B, A == A, A != B, A <= C, A >= C, A == 10 ** 30)
print(A < 1e31, A > 1e29, A == 1e30, 10 ** 30 == float(10 ** 30), 2 ** 64 == 18446744073709551616.0)
print(float(A), float(B), float(C), float(2 ** 1023))
print(A / 7, B / C, A / B, (2 ** 2000) / (2 ** 1990), 1 / A, SMALL / A)
print(str(A), repr(B), f"{A}", f"{A:,}", f"{A:_}", f"{A:x}", f"{A:#o}", f"{B:#b}", f"{A:>40}", f"{A:<40}|", f"{A:^40}|", f"{A:+}", f"{A:040}")
print(f"{A:e}", f"{A:.3f}", f"{A:g}", "%d %i %x %X %o" % (A, B, A, A, A), "%x %o %5d|%-45d|%+d" % (B, B, A, A, A))
print(int("10000000000000000000000000000000000000000"), int("-123456789012345678901234567890"), int("  99999999999999999999  "), int("1_000_000_000_000_000_000_000"))
print(int(1e30), int(-1e30), int(2.0 ** 100), int(float(A)))
s = {A, B, C, 1, 2, 3, 2 ** 64, 2 ** 65, 10 ** 20, 10 ** 25}
print(s)
d = {A: 1, B: 2, C: 3, 2 ** 100: 4, 3 ** 50: 5, 5: 6}
print(d)
print(d[10 ** 30], d[2 ** 100], 10 ** 30 in d, 10 ** 31 in d)
print(A.bit_length(), B.bit_length(), (2 ** 64).bit_length(), (-(2 ** 64)).bit_length(), (0).bit_length(), A.bit_count(), B.bit_count())
print(math.factorial(30), math.comb(100, 50), math.perm(30, 20), math.gcd(A, C), math.gcd(A, 6), math.lcm(A, C), math.isqrt(A), math.isqrt(10 ** 60 + 1))
print(math.log(A), math.log(2 ** 2000), math.log(A, 10), math.log2(2 ** 2000), math.log10(10 ** 400), math.sqrt(A), math.floor(A), math.ceil(B), math.trunc(A))
print(sum([A, B, C]), min(A, B, C), max(A, B, C), sorted([A, B, C, 1, -1]))
x: int = 1
for i in range(1, 60):
    x *= i
    x += i
print(x, x % 1000007, x // 3 ** 20)
print(bool(A), bool(0), A and 5, 0 or B)
print([A, B][0] + [A, B][1], (A, B))
print("abc"[B % 3], "ab" * (A % 3))
print(1 < 2 ** 70 < 3 ** 70, 2 ** 70 > 3.5, -(2 ** 70) < -3.5, 2 ** 70 != 2.5)
print(float(2 ** 53 + 1), float(2 ** 54 + 3), float(2 ** 100 + 2 ** 47), 2 ** 53 + 1 == float(2 ** 53), 2 ** 53 + 1 > float(2 ** 53))
