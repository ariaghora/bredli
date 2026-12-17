# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
xs: list[int] = [1]
print(xs[0] << 62)
print(xs[0] << 63)
