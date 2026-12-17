# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
i: int = True
print(i)
n: int = 62
print(i << n)
n = 63
print(i << n)
print('after')
