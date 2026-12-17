# Integer ** with non-negative constant exponents, including edge bases
print(0 ** 0, 0 ** 1, 0 ** 5, 1 ** 0, 7 ** 0, (-7) ** 0)
print(2 ** 0, 2 ** 1, 2 ** 10, 2 ** 30, 2 ** 31, 2 ** 32)
print((-2) ** 1, (-2) ** 2, (-2) ** 3, (-2) ** 10, (-2) ** 11)
print((-1) ** 1000, (-1) ** 1001, 1 ** 1000)
a: int = 2 ** 62
b: int = (-2) ** 63
c: int = 3 ** 39
d: int = 10 ** 18
print(a, b, c, d)
print(a - 1 + a, b == -9223372036854775807 - 1)
print(-2 ** 2, -(2 ** 2), (-2) ** 2)


def sq(x: int) -> int:
    return x ** 2


def cube(x: int) -> int:
    return x ** 3


print(sq(0), sq(5), sq(-5), sq(3037000499), cube(0), cube(3), cube(-3), cube(2097151))
print(sq(True), cube(True), True ** 2, 2 ** True)
n: int = 5
n **= 3
print(n)
n **= 2
print(n)
