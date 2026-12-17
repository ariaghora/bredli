# print of ints and floats, negative values, large ints, sep between numbers
print(0, 1, -1, 42, -42)
print(9223372036854775807)
print(-9223372036854775807 - 1)
print(1_000_000, 0xFF, 0o17, 0b101)
print(1.5, -2.25, 100.0, 0.5, -0.5)
print(1000000.0, 12345.678)
print(3, 3.0, 3 + 0.0)
print(-0.0, 0.0)
print(7 / 2, 8 / 2, -7 / 2)
print(1, 2, 3, sep='')
print(-1, -2, sep=' and ')
x: int = -5
y: float = -5.5
print(x, y, x * 2, y * 2)
print(x, y, sep='\n')
