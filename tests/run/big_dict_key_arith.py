# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
d: dict[int, int] = {}
k = 9223372036854775806
d[k] = 1
print(d)
k += 1
k += 1
d[k] = 2
print(d)
