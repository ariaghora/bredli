# >> on positive and negative values (floor), counts 0, 1, 62, 63, 64, 100 and huge variable counts
MAX: int = 9223372036854775807
MIN: int = -9223372036854775807 - 1


def shr(a: int, n: int) -> int:
    return a >> n


print(5 >> 0, 5 >> 1, 5 >> 2, 5 >> 3, 5 >> 62, 5 >> 63, 5 >> 64, 5 >> 100)
print(-5 >> 0, -5 >> 1, -5 >> 2, -5 >> 3, -5 >> 62, -5 >> 63, -5 >> 64, -5 >> 100)
print(-1 >> 1, -1 >> 63, -1 >> 64, -1 >> 100, 0 >> 100, 0 >> 0, -8 >> 3, -9 >> 3, -7 >> 1)
print(MAX >> 0, MAX >> 1, MAX >> 62, MAX >> 63, MAX >> 64, MAX >> 100)
print(MIN >> 0, MIN >> 1, MIN >> 62, MIN >> 63, MIN >> 64, MIN >> 100)
for n in range(0, 130, 13):
    print(n, shr(MIN, n), shr(MAX, n), shr(-5, n), shr(5, n), shr(-1, n))
print(shr(5, 1000), shr(-5, 1000), shr(MAX, 9223372036854775807), shr(MIN, 9223372036854775807))
print(shr(-7, 1), shr(-7, 2), shr(-7, 3), shr(7, 1), shr(7, 2), shr(7, 3))
