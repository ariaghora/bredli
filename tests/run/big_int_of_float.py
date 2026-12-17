# F13, arbitrary-precision ints: this program used to end in an OverflowError (64-bit ints); it now prints what python3 prints.
print(int(1e18))
print(int(9.2e18))
print(int(1e30))
print('after')
