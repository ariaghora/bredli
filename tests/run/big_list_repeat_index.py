# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
xs: list[int] = [9223372036854775807] * 3
print(xs[0])
xs[1] = xs[0] + xs[2]
print(xs)
