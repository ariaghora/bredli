# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
def p39(x: int) -> int:
    return x ** 39


def p40(x: int) -> int:
    return x ** 40


print(p40(1))
print(p39(3))
print(p40(3))
