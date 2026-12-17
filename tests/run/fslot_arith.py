# arithmetic on an int held in a float slot: int results stay ints, a float operand makes a float
f: float = 10
print(f + 1, f - 1, f * 3)
print(f // 2, f % 3, f ** 2, f ** 0)
print(f / 2, f / 4, f / 3)
print(f + 0.5, f - 0.5, f * 1.0, f * 0.5)
print(f // 2.0, f % 3.0, f ** 2.0 > 99.0)
print(f // -3, f % -3, -f // 3, -f % 3)
print(f + f, f * f, f - f)
print(1 + f, 2 * f, 100 // f, 100 % f, 100 / f)
print(1.5 + f, 0.5 * f, 25.0 // f, 25.0 % f)
g: float = -4
print(g + 1, g * g, g // 3, g % 3, g / 3, g ** 3)
z: float = 0
print(z + 0, z * 5, z // 1, z % 5, z / 5, z ** 0)
print(z + 0.0, z * 5.0)
big: float = 9223372036854775807
print(big // 2, big % 10, big - big, big // big)
small: float = -9223372036854775807 - 1
print(small // 2, small % 10, small + 1, small // 1)
