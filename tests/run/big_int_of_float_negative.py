# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
def to_int(x: float) -> int:
    return int(x)


print(to_int(-9223372036854775808.0))
print(to_int(-1e30))
print('after')
