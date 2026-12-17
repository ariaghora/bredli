# precedence of & | ^ ~ << >> against + * ** comparisons, not, and, or
x: int = 6
y: int = 3
print(1 + 2 << 3, 1 << 2 + 3, 2 * 3 << 1, 1 << 2 * 3, 16 >> 1 + 1, 16 >> 1 - 1)
print(5 & 3 == 1, 5 & 3 == 0, 6 | 1 == 7, 6 ^ 3 == 5, 1 < 2 | 4, 8 >> 1 == 4, 1 << 3 > 4)
print(x & y + 1, x + y & 1, x | y & 1, (x | y) & 1, x ^ y & 2, x | y ^ 5)
print(1 | 2 ^ 3 & 4, ((1 | 2) ^ 3) & 4, 1 | (2 ^ (3 & 4)))
print(~x + 1, ~(x + 1), -x >> 1, ~x << 1, ~x & 7, ~2 ** 2, -2 ** 2, ~-2 ** 2, - ~3)
print(x << 1 | 1, x << 1 & 12, 1 << 3 & 15, 255 >> 4 & 3, x >> 1 << 1)
print(x & y == y, x & y != 0, x & 1 == 0 and y & 1 == 1, not x & 1, not x & 2)
print(2 ** 3 << 1, 2 << 3 ** 2, 1 << 2 << 3, 256 >> 2 >> 3, 1 << 3 >> 2)
print(x & 1 or y & 4 or 9, x & 2 and y & 1, 0 | 0 or 5, 3 & 0 and 7)
flag: bool = x & 1 == 0
print(flag, x & 1 == 0 if y & 1 else False)
