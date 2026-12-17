# math.factorial, comb, perm, lcm and isqrt next to the 64-bit edge: every result fits in 64 bits (the first one past the edge
# raises OverflowError in canopy, see tests/runtime_errors/portable_overflow_edges.py)
import math

MAX: int = 9223372036854775807


def fact(n: int) -> int:
    return math.factorial(n)


print(fact(0), fact(1), fact(2), fact(19), fact(20))
print(math.comb(62, 31), math.comb(64, 32), math.comb(66, 33), math.comb(66, 1), math.comb(67, 1), math.comb(100, 2), math.comb(100, 98))
print(math.comb(3810779, 3), math.comb(3810779, 3810776), math.comb(121977, 4), math.comb(16175, 5), math.comb(4337, 6), math.comb(361, 10), math.comb(83, 20))
print(math.comb(MAX, 1), math.comb(MAX, MAX - 1), math.comb(MAX, 0), math.comb(MAX, MAX), math.comb(5, 9), math.comb(0, 0), math.comb(4294967296, 2))
print(math.perm(20), math.perm(20, 20), math.perm(21, 1), math.perm(MAX, 1), math.perm(3037000500, 2), math.perm(2097153, 3), math.perm(55110, 4))
print(math.perm(5, 0), math.perm(5, 7), math.perm(0, 0), math.perm(20, None), math.perm(10), math.perm(10, 3))
print(math.lcm(3037000499, 3037000500), math.lcm(MAX, 1), math.lcm(MAX, MAX), math.lcm(MAX, 0), math.lcm(1 << 62, 1 << 61), math.lcm(4294967296, 2147483647))
print(math.lcm(-5, 3), math.lcm(2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47), math.lcm(), math.lcm(0), math.lcm(6, 4, 10), math.lcm(1 << 62))
print(math.isqrt(0), math.isqrt(1), math.isqrt(2), math.isqrt(3), math.isqrt(4), math.isqrt(15), math.isqrt(16), math.isqrt(17), math.isqrt(99), math.isqrt(100))
print(math.isqrt(MAX), math.isqrt(MAX - 1), math.isqrt(3037000499 * 3037000499), math.isqrt(3037000499 * 3037000499 - 1), math.isqrt(3037000499 * 3037000499 + 1))
print(math.isqrt(4503599761588224), math.isqrt(4503599761588223), math.isqrt(9007199254740993), math.isqrt(9007199254740992), math.isqrt(1 << 62), math.isqrt((1 << 62) - 1))
print(math.gcd(MAX, MAX - 1), math.gcd(1 << 62, 1 << 40), math.gcd(MAX, 0), math.gcd(-MAX, MAX))
