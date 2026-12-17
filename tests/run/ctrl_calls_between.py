# functions calling each other, helpers used inside loops and conditions
def square(n: int) -> int:
    return n * n


def cube(n: int) -> int:
    return n * square(n)


def sum_squares(n: int) -> int:
    t: int = 0
    for i in range(1, n + 1):
        t += square(i)
    return t


def is_small(n: int) -> bool:
    return square(n) < 50


def describe(n: int) -> str:
    if is_small(n):
        return str(n) + ' is small, cube ' + str(cube(n))
    return str(n) + ' is big, square ' + str(square(n))


for i in range(5, 10):
    print(describe(i))
print(sum_squares(10), sum_squares(0), sum_squares(100))
print(square(square(square(3))))
print(cube(-3), square(-3), cube(0))
print(square(2) + cube(2) * square(1))
