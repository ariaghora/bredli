# True division of ints returns float, including negatives and big values
def div(a: int, b: int) -> float:
    return a / b


print(div(1, 2), div(-1, 2), div(1, -2), div(-1, -2))
print(div(1, 3), div(2, 3), div(-1, 3), div(10, 4))
print(div(6, 3), div(0, 5), div(0, -5), div(-6, 3))
print(div(9007199254740993, 1), div(9007199254740992, 1))
print(div(9223372036854775807, 1), div(-9223372036854775807, 1))
print(div(9223372036854775807, 9223372036854775807))
print(div(1, 9223372036854775807))
print(div(7, 7), div(100, 8), div(1, 10), div(22, 7))
print(1 / 3 + 1 / 3 + 1 / 3, 10 / 5 * 2, 2 ** 3 / 4)
print(div(True, 2), True / 2, 5 / True)
