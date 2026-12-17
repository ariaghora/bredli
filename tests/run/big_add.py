# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
def add(a: int, b: int) -> int:
    return a + b


print("before")
print(add(9223372036854775806, 1))
print(add(9223372036854775807, 1))
print("after")
