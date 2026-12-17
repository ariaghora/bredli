# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
print('start')
x: int = 3 << 62
print(x)
