# << precedence and associativity: lower than + and *, higher than comparisons, left associative
print(1 << 2 + 1, 1 << 2 * 3, 4 + 1 << 2, 2 * 3 << 1)
print(1 << 2 << 3, (1 << 2) << 3, 1 << (2 << 3))
print(-1 << 2, -(1 << 2), - 1 << 2, +1 << 2)
print(2 ** 3 << 1, 1 << 2 ** 3, 3 << 2 ** 2)
print(1 << 3 < 20, 1 << 3 == 8, 1 << 3 > 7, 8 == 1 << 3)
print(1 << 3 if 1 << 1 == 2 else 0, not 1 << 0, 1 << 1 and 2 << 1)
print(10 // 3 << 1, 10 % 4 << 2, 7 // 2 << 2 // 2)
print(1 << 2 - 1, 1 << 5 - 3 * 1)
n: int = 3
print(1 << n + 1, n << n, n << 1 << 1, 1 << n < 9 < 1 << 4)
