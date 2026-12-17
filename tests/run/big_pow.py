# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
def p62(x: int) -> int:
    return x ** 62


def p63(x: int) -> int:
    return x ** 63


print(p62(2))
print(p63(-2))
print(p63(2))
print("after")
