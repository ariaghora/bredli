# & | ^ with positive, negative and near-limit operands
MAX: int = 9223372036854775807
MIN: int = -9223372036854775807 - 1


def f(a: int, b: int) -> None:
    print(a & b, a | b, a ^ b)


print(12 & 10, 12 | 10, 12 ^ 10)
print(-12 & 10, -12 | 10, -12 ^ 10)
print(12 & -10, 12 | -10, 12 ^ -10)
print(-12 & -10, -12 | -10, -12 ^ -10)
print(0 & MAX, 0 | MIN, 0 ^ -1, -1 & MIN, -1 | 0, -1 ^ -1)
print(MAX & MIN, MAX | MIN, MAX ^ MIN, MAX & MAX, MIN | MIN, MIN ^ MIN)
print(MAX & -1, MIN & -1, MAX ^ -1, MIN ^ -1, MAX | -2, MIN | 1)
print(MAX & 255, MIN | 255, MAX ^ 255, MIN ^ 255, MAX | 255)
print(0xF0F0 & 0xFF00, 0b1010 ^ 0b0110, 0o17 | 0o360, 0xFFFF_FFFF & -1)
f(0, 0)
f(1, -1)
f(MAX, 1)
f(MIN, 1)
f(MIN, MAX)
f(-MAX, MAX)
f(4611686018427387904, -4611686018427387904)
f(2147483647, -2147483648)
f(-2147483648, -2147483648)
a: int = 123456789
b: int = -987654321
print(~(a & b) == (~a | ~b), ~(a | b) == (~a & ~b), (a ^ b) == (a | b) - (a & b))
