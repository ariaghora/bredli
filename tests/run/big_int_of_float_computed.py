# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
x: float = 1e6
print(int(x))
x = x * x
print(int(x))
x = x * x
print(int(x))
print('after')
