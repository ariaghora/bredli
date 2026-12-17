# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
def mul(a: int, b: int) -> int:
    return a * b


print(mul(-3037000500, 3037000500))
