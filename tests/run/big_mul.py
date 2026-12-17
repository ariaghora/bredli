# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
def mul(a: int, b: int) -> int:
    return a * b


print(mul(2147483648, 2147483648))
print(mul(4294967296, 4294967296))
print("after")
