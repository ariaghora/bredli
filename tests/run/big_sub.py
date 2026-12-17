# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
def sub(a: int, b: int) -> int:
    return a - b


int_min = -9223372036854775807 - 1
print(sub(-1, 9223372036854775807))
print(sub(int_min, 1))
print("after")
