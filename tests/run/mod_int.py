# Integer % takes the sign of the divisor, all four sign combinations
def md(a: int, b: int) -> int:
    return a % b


print(md(7, 2), md(-7, 2), md(7, -2), md(-7, -2))
print(md(6, 3), md(-6, 3), md(6, -3), md(-6, -3))
print(md(1, 2), md(-1, 2), md(1, -2), md(-1, -2))
print(md(0, 5), md(0, -5), md(5, 5), md(-5, 5), md(5, -5), md(-5, -5))
print(md(1, 1000), md(-1, 1000), md(1, -1000), md(-1, -1000))
print(md(100, 7), md(-100, 7), md(100, -7), md(-100, -7))
print(7 % 2, -7 % 2, 7 % -2, -7 % -2)
print(md(5, 1), md(-5, 1), md(5, -1), md(-5, -1))
print(md(True, 2), md(5, True), True % True)
for a in range(-4, 5):
    print(a, md(a, 3), md(a, -3))
