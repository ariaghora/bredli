# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
xs: list[int] = [9223372036854775806]
print(xs)
xs[0] += 1
print(xs)
xs[0] += 1
print(xs)
