# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
xs: list[int] = [10]
print(xs[0] ** 18)
print(xs[0] ** 19)
