# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
xs: list[int] = [1, 2, 3, 5000000000]
print([x * x for x in xs[:3]])
print([x * x for x in xs])
