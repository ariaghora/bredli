# << within the 64-bit range: constants and values, zero and negative left operands
print(1 << 0, 1 << 1, 1 << 10, 1 << 31, 1 << 32, 1 << 62)
print(0 << 0, 0 << 1, 0 << 63, 0 << 64, 0 << 100, 0 << 1000)
print(3 << 10, 5 << 3, 7 << 60, 3 << 61)
print(-1 << 0, -1 << 1, -1 << 62, -1 << 63)
print(-5 << 3, -3 << 61, -2 << 62, -7 << 0)
print((1 << 62) - 1 + (1 << 62))
print(((1 << 62) - 1) * 2 + 1)
x: int = 1 << 62
print(x, -x, x - 1 + x)
min_int: int = -1 << 63
print(min_int, min_int == -9223372036854775807 - 1)
print(123456789 << 20, -123456789 << 20)
print(2 << 61, -2 << 61, 1 << 61 << 1)
print(255 << 8)
