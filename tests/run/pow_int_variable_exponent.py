# int ** int with a variable exponent.
def power(base: int, exp: int) -> object:
    return base ** exp


print(power(2, 3), power(2, -1), power(-2, -3), power(0, 5), power(10, 0), power(3, -2))
x: int = 2
y = x ** -1
print(y)
a: int = True
print(a ** -1, a ** (-1), a ** 2)
for n in range(-3, 4):
    print(2 ** n, (-3) ** n, 7 ** n)
z = 2
z **= 3
print(z)
print(2 ** 62 if x > 0 else 0)


def bits(n: int) -> int:
    return 2 ** n if n >= 0 else 0


print(bits(5), bits(-1))
