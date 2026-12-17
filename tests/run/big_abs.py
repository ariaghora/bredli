# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
int_min = -9223372036854775807 - 1
print(abs(int_min + 1))
print(abs(int_min))
print("after")
