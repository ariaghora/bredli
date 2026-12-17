# Integer // rounds toward negative infinity, all four sign combinations
def fd(a: int, b: int) -> int:
    return a // b


print(fd(7, 2), fd(-7, 2), fd(7, -2), fd(-7, -2))
print(fd(6, 3), fd(-6, 3), fd(6, -3), fd(-6, -3))
print(fd(1, 2), fd(-1, 2), fd(1, -2), fd(-1, -2))
print(fd(0, 5), fd(0, -5), fd(5, 5), fd(-5, 5), fd(5, -5), fd(-5, -5))
print(fd(1, 1000), fd(-1, 1000), fd(1, -1000), fd(-1, -1000))
print(fd(100, 7), fd(-100, 7), fd(100, -7), fd(-100, -7))
print(7 // 2, -7 // 2, 7 // -2, -7 // -2)
print(fd(True, 2), fd(5, True), True // True)
for a in range(-4, 5):
    print(a, fd(a, 3), fd(a, -3))
