# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
def neg(a: int) -> int:
    return -a


int_min = -9223372036854775807 - 1
print(neg(-9223372036854775807))
print(neg(int_min))
print("after")
