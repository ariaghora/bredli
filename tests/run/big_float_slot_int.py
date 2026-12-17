# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
f: float = 9223372036854775806
print(f)
f += 1
print(f)
f += 1
print(f)
