# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
print(sum(i * i for i in range(5)))
xs: list[int] = [1, 3037000500, 2]
print(sum(x * x for x in xs))
